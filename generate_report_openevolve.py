

from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import sys
from pathlib import Path


# Estas expresiones sirven para leer lineas concretas de los logs de OpenEvolve.
PATRON_ITERACION_LOG = re.compile(
    r"Iteration (?P<iteration>\d+): Program (?P<child>[\w-]+) "
    r"\(parent: (?P<parent>[\w-]+)\) completed"
)
PATRON_METRICA_LOG = re.compile(r"(?P<name>[a-zA-Z_]+)=(?P<value>-?\d+(?:\.\d+)?)")
PATRON_WARNING_ERROR = re.compile(r"\b(?:WARNING|ERROR)\b")


def main() -> int:
    argumentos = leer_argumentos()

    carpeta_experimento = argumentos.experiment_dir.resolve()
    if not carpeta_experimento.is_dir():
        raise SystemExit(f"No existe la carpeta del experimento: {carpeta_experimento}")

    carpeta_salida = argumentos.output_dir or (
        carpeta_experimento / normalizar_nombre_informe(argumentos.name)
    )
    carpeta_salida = carpeta_salida.resolve()
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    datos = preparar_datos_del_informe(carpeta_experimento, argumentos.method)

    ruta_resumen = carpeta_salida / "summary.md"
    ruta_csv = carpeta_salida / "iterations.csv"

    escribir_resumen(datos, ruta_resumen)
    escribir_csv_iteraciones(datos["tabla_iteraciones"], ruta_csv)

    print(f"Resumen: {ruta_resumen}")
    print(f"Resultados por iteracion: {ruta_csv}")
    return 0


def leer_argumentos():
    parser = argparse.ArgumentParser(
        description="Genera summary.md para un experimento."
    )
    parser.add_argument("experiment_dir", type=Path)
    parser.add_argument("--method", default="OpenEvolve base")
    parser.add_argument("--name", nargs="?", const="resumen", default="resumen")
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser.parse_args()


def normalizar_nombre_informe(nombre: str | None) -> str:
    nombre_normalizado = (nombre or "").strip()
    return nombre_normalizado or "resumen"


def preparar_datos_del_informe(carpeta_experimento: Path, metodo: str) -> dict:
    """Coordina el proceso de lectura y calculo."""

    metadatos = leer_json(carpeta_experimento / "experiment_metadata.json")
    if metadatos.get("method") == "random_search":
        raise RuntimeError(
            "Este experimento es random_search. Usa generate_report_random.py."
        )

    ruta_config = buscar_yaml_de_configuracion(carpeta_experimento, metadatos)
    configuracion = leer_resumen_configuracion(ruta_config) if ruta_config else {}

    programas_guardados = leer_programas_de_checkpoints(carpeta_experimento)
    pipeline_inicial = buscar_pipeline_inicial(programas_guardados)
    if pipeline_inicial is None:
        raise RuntimeError("No se encontro ningun programa con iteration_found=0.")

    mejor_pipeline = leer_mejor_pipeline(carpeta_experimento)

    # evolution_trace suele contener el detalle de las propuestas evaluadas.
    propuestas_trace = leer_jsonl(carpeta_experimento / "evolution_trace.jsonl")

    # Los logs dicen cuantas iteraciones terminaron realmente.
    datos_log = leer_datos_de_logs(carpeta_experimento)

    # Combinamos ambas fuentes. Si falta una iteracion en evolution_trace, intentamos
    # recuperarla desde checkpoints.
    propuestas = reconstruir_propuestas_evaluadas(
        propuestas_trace,
        datos_log["iteraciones_completadas"],
        programas_guardados,
    )

    tabla_iteraciones = crear_tabla_iteraciones(pipeline_inicial, propuestas)

    bac_inicial = obtener_metrica(pipeline_inicial, "balanced_accuracy")
    mejor_bac = obtener_metrica(mejor_pipeline, "balanced_accuracy")
    if mejor_bac is None:
        mejor_bac = max(fila["candidate_bac"] for fila in tabla_iteraciones)

    codigos_generados = [
        propuesta.get("child_code", "")
        for propuesta in propuestas
        if propuesta.get("child_code")
    ]
    configuraciones_distintas = {
        firma_pipeline(codigo)
        for codigo in codigos_generados
    }
    configuraciones_con_inicial = set(configuraciones_distintas)
    configuraciones_con_inicial.add(firma_pipeline(pipeline_inicial.get("code", "")))

    iteraciones_log = {
        item["iteration"]
        for item in datos_log["iteraciones_completadas"]
    }
    iteraciones_trace = {
        item["iteration"]
        for item in propuestas_trace
    }
    iteraciones_recuperadas = sorted(iteraciones_log - iteraciones_trace)

    total_iteraciones_pedidas = int(
        metadatos.get("iterations")
        or configuracion.get("max_iterations")
        or 0
    )
    iteraciones_sin_evaluacion = sorted(
        set(range(1, total_iteraciones_pedidas + 1)) - iteraciones_log
    )

    filas_propuestas = tabla_iteraciones[1:]

    return {
        "carpeta_experimento": carpeta_experimento,
        "metodo": metodo,
        "metadatos": metadatos,
        "ruta_config": ruta_config,
        "configuracion": configuracion,
        "pipeline_inicial": pipeline_inicial,
        "mejor_pipeline": mejor_pipeline,
        "tabla_iteraciones": tabla_iteraciones,
        "bac_inicial": bac_inicial,
        "mejor_bac": mejor_bac,
        "iteracion_mejor_bac": primera_iteracion_con_bac(tabla_iteraciones, mejor_bac),
        "num_propuestas": len(filas_propuestas),
        "num_propuestas_validas": sum(fila["valid_pipeline"] == 1.0 for fila in filas_propuestas),
        "num_propuestas_invalidas": sum(fila["valid_pipeline"] == 0.0 for fila in filas_propuestas),
        "num_configuraciones_generadas_distintas": len(configuraciones_distintas),
        "num_configuraciones_distintas_con_inicial": len(configuraciones_con_inicial),
        "num_nuevos_mejores": sum(fila["new_global_best"] for fila in filas_propuestas),
        "num_entradas_trace": len(propuestas_trace),
        "iteraciones_recuperadas_fuera_de_trace": iteraciones_recuperadas,
        "iteraciones_sin_evaluacion": iteraciones_sin_evaluacion,
        "warnings": datos_log["warnings"],
        "errores_parseo": datos_log["errores_parseo"],
        "errores_llm": datos_log["errores_llm"],
    }


def leer_json(ruta: Path) -> dict:
    if not ruta.exists():
        return {}
    return json.loads(ruta.read_text(encoding="utf-8-sig"))


def leer_jsonl(ruta: Path) -> list[dict]:
    if not ruta.exists():
        return []

    elementos = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.strip():
            elementos.append(json.loads(linea))
    return elementos


def escribir_csv_iteraciones(tabla_iteraciones: list[dict], ruta: Path) -> None:
    if not tabla_iteraciones:
        return

    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=tabla_iteraciones[0].keys())
        escritor.writeheader()
        escritor.writerows(tabla_iteraciones)


def buscar_yaml_de_configuracion(carpeta_experimento: Path, metadatos: dict) -> Path | None:
    nombre_config = Path(metadatos.get("config") or "").name
    if nombre_config and (carpeta_experimento / nombre_config).exists():
        return carpeta_experimento / nombre_config

    candidatos = sorted(carpeta_experimento.glob("*.yaml"))
    candidatos += sorted(carpeta_experimento.glob("*.yml"))
    return candidatos[0] if candidatos else None


def leer_resumen_configuracion(ruta: Path) -> dict:
    """Lee solo los campos del YAML que necesitamos para el resumen."""

    texto = ruta.read_text(encoding="utf-8")

    # Si PyYAML esta instalado, lo usamos. Si no, usamos una lectura por regex.
    try:
        import yaml

        datos = yaml.safe_load(texto) or {}
        llm = datos.get("llm", {})
        database = datos.get("database", {})
        modelos = llm.get("models", [])
        return {
            "max_iterations": datos.get("max_iterations"),
            "random_seed": datos.get("random_seed"),
            "diff_based_evolution": datos.get("diff_based_evolution"),
            "model": modelos[0].get("name") if modelos else None,
            "temperature": llm.get("temperature"),
            "max_tokens": llm.get("max_tokens"),
            "population_size": database.get("population_size"),
            "archive_size": database.get("archive_size"),
            "num_islands": database.get("num_islands"),
            "feature_dimensions": database.get("feature_dimensions", []),
        }
    except ImportError:
        return leer_resumen_configuracion_sin_yaml(texto)


def leer_resumen_configuracion_sin_yaml(texto: str) -> dict:
    seccion_llm = extraer_seccion_yaml(texto, "llm")
    seccion_database = extraer_seccion_yaml(texto, "database")
    return {
        "max_iterations": leer_valor_yaml(texto, "max_iterations"),
        "random_seed": leer_valor_yaml(texto, "random_seed"),
        "diff_based_evolution": leer_valor_yaml(texto, "diff_based_evolution"),
        "model": leer_primer_modelo_llm(seccion_llm),
        "temperature": leer_valor_yaml(seccion_llm, "temperature"),
        "max_tokens": leer_valor_yaml(seccion_llm, "max_tokens"),
        "population_size": leer_valor_yaml(seccion_database, "population_size"),
        "archive_size": leer_valor_yaml(seccion_database, "archive_size"),
        "num_islands": leer_valor_yaml(seccion_database, "num_islands"),
        "feature_dimensions": leer_lista_yaml(seccion_database, "feature_dimensions"),
    }


def extraer_seccion_yaml(texto: str, nombre: str) -> str:
    patron = rf"^{re.escape(nombre)}:\s*\n(?P<body>(?:(?:  |\s*$).*\n?)*)"
    coincidencia = re.search(patron, texto, flags=re.MULTILINE)
    return coincidencia.group("body") if coincidencia else ""


def leer_valor_yaml(texto: str, clave: str):
    coincidencia = re.search(
        rf"^\s*{re.escape(clave)}:\s*(.+?)\s*$",
        texto,
        flags=re.MULTILINE,
    )
    if not coincidencia:
        return None

    valor = coincidencia.group(1).strip().strip("\"'")
    if valor.lower() in {"true", "false"}:
        return valor.lower() == "true"
    try:
        return int(valor)
    except ValueError:
        try:
            return float(valor)
        except ValueError:
            return valor


def leer_lista_yaml(texto: str, clave: str) -> list[str]:
    coincidencia = re.search(
        rf"^\s*{re.escape(clave)}:\s*\n(?P<items>(?:\s+-\s+.+\n?)*)",
        texto,
        flags=re.MULTILINE,
    )
    if not coincidencia:
        return []

    return [
        item.strip().strip("\"'")
        for item in re.findall(
            r"^\s*-\s+(.+?)\s*$",
            coincidencia.group("items"),
            flags=re.MULTILINE,
        )
    ]


def leer_primer_modelo_llm(texto_llm: str) -> str | None:
    coincidencia = re.search(
        r"^\s*-\s+name:\s*[\"']?([^\"'\n]+)",
        texto_llm,
        flags=re.MULTILINE,
    )
    return coincidencia.group(1).strip() if coincidencia else None


def leer_programas_de_checkpoints(carpeta_experimento: Path) -> dict[str, dict]:
    """Carga los programas guardados en checkpoints/*/programs/*.json."""

    programas = {}
    for ruta in sorted(carpeta_experimento.glob("checkpoints/*/programs/*.json")):
        try:
            programa = leer_json(ruta)
        except json.JSONDecodeError:
            continue

        program_id = programa.get("id")
        if program_id and program_id not in programas:
            programas[program_id] = programa
    return programas


def buscar_pipeline_inicial(programas: dict[str, dict]) -> dict | None:
    for programa in programas.values():
        if programa.get("iteration_found") == 0:
            return programa
    return None


def leer_mejor_pipeline(carpeta_experimento: Path) -> dict:
    """Lee best/best_program_info.json y anade el codigo de best_program.py."""

    mejor = leer_json(carpeta_experimento / "best" / "best_program_info.json")
    mejor["code"] = leer_texto(carpeta_experimento / "best" / "best_program.py")
    return mejor


def leer_texto(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8") if ruta.exists() else ""


def leer_datos_de_logs(carpeta_experimento: Path) -> dict:
    """Lee los logs para saber que iteraciones terminaron y si hubo errores."""

    iteraciones_completadas = []
    warnings = []
    iteracion_pendiente = None

    for ruta_log in sorted((carpeta_experimento / "logs").glob("*.log")):
        lineas = ruta_log.read_text(encoding="utf-8", errors="replace").splitlines()
        for linea in lineas:
            coincidencia_iteracion = PATRON_ITERACION_LOG.search(linea)
            if coincidencia_iteracion:
                iteracion_pendiente = {
                    "iteration": int(coincidencia_iteracion.group("iteration")),
                    "child_id": coincidencia_iteracion.group("child"),
                    "parent_id": coincidencia_iteracion.group("parent"),
                }
                continue

            if iteracion_pendiente and "Metrics:" in linea:
                iteracion_pendiente["child_metrics"] = leer_metricas_de_linea_log(linea)
                iteraciones_completadas.append(iteracion_pendiente)
                iteracion_pendiente = None

            if PATRON_WARNING_ERROR.search(linea):
                warnings.append(linea.strip())

    # Si hay logs repetidos, nos quedamos con una entrada por numero de iteracion.
    por_iteracion = {
        item["iteration"]: item
        for item in iteraciones_completadas
    }
    iteraciones_completadas = [
        por_iteracion[numero]
        for numero in sorted(por_iteracion)
    ]

    warnings_minuscula = [linea.lower() for linea in warnings]

    return {
        "iteraciones_completadas": iteraciones_completadas,
        "warnings": warnings,
        "errores_parseo": [
            linea for linea in warnings_minuscula
            if "no valid code" in linea or "no valid diffs" in linea
        ],
        "errores_llm": [
            linea for linea in warnings_minuscula
            if "llm generation failed" in linea or "rate_limit" in linea
        ],
    }


def leer_metricas_de_linea_log(linea: str) -> dict[str, float]:
    metricas = {}
    for coincidencia in PATRON_METRICA_LOG.finditer(linea):
        metricas[coincidencia.group("name")] = float(coincidencia.group("value"))
    return metricas


def reconstruir_propuestas_evaluadas(
    propuestas_trace: list[dict],
    iteraciones_log: list[dict],
    programas_guardados: dict[str, dict],
) -> list[dict]:
    """Une evolution_trace, logs y checkpoints en una lista de propuestas."""

    trace_por_iteracion = {
        propuesta["iteration"]: dict(propuesta, source="evolution_trace")
        for propuesta in propuestas_trace
    }

    propuestas = []
    for iteracion_log in iteraciones_log:
        numero_iteracion = iteracion_log["iteration"]

        if numero_iteracion in trace_por_iteracion:
            propuestas.append(trace_por_iteracion[numero_iteracion])
            continue

        child_id = iteracion_log["child_id"]
        if child_id in programas_guardados:
            propuestas.append(
                propuesta_desde_checkpoint(programas_guardados[child_id], iteracion_log)
            )
            continue

        propuestas.append(propuesta_desde_log(iteracion_log))

    if not propuestas:
        propuestas = list(trace_por_iteracion.values())

    return sorted(propuestas, key=lambda item: item["iteration"])


def propuesta_desde_checkpoint(programa: dict, iteracion_log: dict) -> dict:
    return {
        "iteration": int(programa.get("iteration_found", iteracion_log["iteration"])),
        "source": "checkpoint_recovery",
        "parent_id": programa.get("parent_id", iteracion_log.get("parent_id", "")),
        "child_id": programa.get("id", iteracion_log.get("child_id", "")),
        "parent_metrics": programa.get("metadata", {}).get("parent_metrics", {}),
        "child_metrics": programa.get("metrics", iteracion_log.get("child_metrics", {})),
        "child_code": programa.get("code", ""),
    }


def propuesta_desde_log(iteracion_log: dict) -> dict:
    return {
        "iteration": iteracion_log["iteration"],
        "source": "log_only",
        "parent_id": iteracion_log.get("parent_id", ""),
        "child_id": iteracion_log.get("child_id", ""),
        "parent_metrics": {},
        "child_metrics": iteracion_log.get("child_metrics", {}),
        "child_code": "",
    }


def crear_tabla_iteraciones(pipeline_inicial: dict, propuestas: list[dict]) -> list[dict]:
    """Crea una tabla interna con la evolucion de las metricas."""

    mejor_bac_acumulado = obtener_metrica(pipeline_inicial, "balanced_accuracy")

    filas = [
        crear_fila_csv(
            iteration=0,
            source="checkpoint_initial",
            child_id=pipeline_inicial.get("id", ""),
            child_metrics=pipeline_inicial.get("metrics", {}),
            child_code=pipeline_inicial.get("code", ""),
            best_bac_accumulated=mejor_bac_acumulado,
        )
    ]

    for propuesta in propuestas:
        bac_propuesta = obtener_metrica(propuesta.get("child_metrics", {}), "balanced_accuracy")
        bac_padre = obtener_metrica(propuesta.get("parent_metrics", {}), "balanced_accuracy")

        es_nuevo_mejor = bac_propuesta is not None and bac_propuesta > mejor_bac_acumulado
        if es_nuevo_mejor:
            mejor_bac_acumulado = bac_propuesta

        filas.append(
            crear_fila_csv(
                iteration=propuesta["iteration"],
                source=propuesta.get("source", ""),
                parent_id=propuesta.get("parent_id", ""),
                child_id=propuesta.get("child_id", ""),
                parent_bac=bac_padre,
                child_metrics=propuesta.get("child_metrics", {}),
                child_code=propuesta.get("child_code", ""),
                improves_parent=(
                    bac_propuesta > bac_padre
                    if bac_propuesta is not None and bac_padre is not None
                    else ""
                ),
                new_global_best=es_nuevo_mejor,
                best_bac_accumulated=mejor_bac_acumulado,
                eval_seconds=obtener_eval_seconds(propuesta),
            )
        )

    return filas


def crear_fila_csv(
    iteration: int,
    source: str,
    child_id: str,
    child_metrics: dict,
    child_code: str,
    best_bac_accumulated: float,
    parent_id: str = "",
    parent_bac: float | None = None,
    improves_parent=False,
    new_global_best=False,
    eval_seconds: float | None = None,
) -> dict:
    return {
        "iteration": iteration,
        "source": source,
        "parent_id": parent_id,
        "child_id": child_id,
        "parent_bac": "" if parent_bac is None else parent_bac,
        "candidate_bac": obtener_metrica(child_metrics, "balanced_accuracy"),
        "accuracy": obtener_metrica(child_metrics, "accuracy"),
        "valid_pipeline": obtener_metrica(child_metrics, "valid_pipeline"),
        "model": obtener_modelo_del_codigo(child_code),
        "improves_parent": improves_parent,
        "new_global_best": new_global_best,
        "best_bac_accumulated": best_bac_accumulated,
        "eval_seconds": "" if eval_seconds is None else eval_seconds,
        "pipeline_signature": firma_pipeline(child_code),
    }


def obtener_eval_seconds(propuesta: dict) -> float | None:
    metadata = propuesta.get("metadata", {})
    if not isinstance(metadata, dict):
        return None

    valor = metadata.get("iteration_time")
    return float(valor) if valor is not None else None


def obtener_metrica(contenedor: dict, nombre: str) -> float | None:
    metricas = contenedor.get("metrics", contenedor)
    valor = metricas.get(nombre) if isinstance(metricas, dict) else None
    return float(valor) if valor is not None else None


def extraer_configuracion_pipeline(codigo: str) -> dict | None:
    """Extrae el diccionario devuelto por get_pipeline_config()."""

    if not codigo:
        return None

    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return None

    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.FunctionDef) and nodo.name == "get_pipeline_config":
            for sentencia in ast.walk(nodo):
                if isinstance(sentencia, ast.Return):
                    try:
                        valor = ast.literal_eval(sentencia.value)
                    except ValueError:
                        return None
                    return valor if isinstance(valor, dict) else None

    return None


def firma_pipeline(codigo: str) -> str:
    """Convierte un pipeline en texto comparable para contar configuraciones distintas."""

    configuracion = extraer_configuracion_pipeline(codigo)
    if configuracion is not None:
        return json.dumps(configuracion, sort_keys=True, separators=(",", ":"))
    return " ".join(codigo.split()) if codigo else ""


def obtener_modelo_del_codigo(codigo: str) -> str:
    configuracion = extraer_configuracion_pipeline(codigo)
    return str(configuracion.get("model", "")) if configuracion else ""


def primera_iteracion_con_bac(tabla: list[dict], bac_objetivo: float | None) -> int | None:
    if bac_objetivo is None:
        return None

    for fila in sorted(tabla, key=lambda item: item["iteration"]):
        bac_fila = fila["candidate_bac"]
        if bac_fila is not None and abs(bac_fila - bac_objetivo) < 1e-12:
            return int(fila["iteration"])

    return None


def escribir_resumen(datos: dict, ruta: Path) -> None:
    metadatos = datos["metadatos"]
    dataset = metadatos.get("dataset", {})
    configuracion = datos["configuracion"]
    train_metrics = metadatos.get("train_metrics", {})
    test_metrics = metadatos.get("test_metrics", {})
    train_accuracy = train_metrics.get("accuracy")
    train_bac = train_metrics.get("balanced_accuracy", datos["mejor_bac"])
    test_accuracy = test_metrics.get("test_accuracy")
    test_bac = test_metrics.get("test_balanced_accuracy")
    mejora = train_bac - datos["bac_inicial"]

    texto = f"""# Informe de experimento - {dataset.get("dataset", "unknown")}

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `{dataset.get("dataset", "N/A")}` |
| Metodo | `{datos["metodo"]}` |
| Fecha de ejecucion | `{metadatos.get("created_at", "N/A")}` |
| Duracion del experimento | `{formatear_duracion(metadatos)}` |
| Muestras | `{dataset.get("n_samples", "N/A")}` |
| Variables | `{dataset.get("n_features", "N/A")}` |
| Modelo LLM | `{configuracion.get("model", "N/A")}` |
| Iteraciones solicitadas | `{metadatos.get("iterations", configuracion.get("max_iterations", "N/A"))}` |
| Semilla | `{configuracion.get("random_seed", "N/A")}` |
| Temperatura | `{configuracion.get("temperature", "N/A")}` |
| max_tokens | `{configuracion.get("max_tokens", "N/A")}` |
| Tamano de poblacion | `{configuracion.get("population_size", "N/A")}` |
| Tamano de archivo | `{configuracion.get("archive_size", "N/A")}` |
| Islas | `{configuracion.get("num_islands", "N/A")}` |
| feature_dimensions | `{", ".join(configuracion.get("feature_dimensions", [])) or "N/A"}` |
| diff_based_evolution | `{configuracion.get("diff_based_evolution", "N/A")}` |

## Resultados

| Medida | Valor |
|---|---:|
| BAC inicial | `{formatear_float(datos["bac_inicial"])}` |
| Accuracy CV train del mejor | `{formatear_float(train_accuracy)}` |
| BAC CV train del mejor | `{formatear_float(train_bac)}` |
| Mejora absoluta de BAC CV train | `{formatear_signo(mejora)}` |
| Accuracy test final | `{formatear_float(test_accuracy)}` |
| BAC test final | `{formatear_float(test_bac)}` |
| Primera iteracion que alcanza el mejor BAC CV train | `{datos["iteracion_mejor_bac"]}` |
| Propuestas evaluadas | `{datos["num_propuestas"]}` |
| Propuestas no evaluadas | `{len(datos["iteraciones_sin_evaluacion"])}` |
| Propuestas evaluadas validas | `{datos["num_propuestas_validas"]}` |
| Propuestas evaluadas invalidas | `{datos["num_propuestas_invalidas"]}` |
| Configuraciones distintas + pipeline inicial | `{datos["num_configuraciones_distintas_con_inicial"]}` |
| Propuestas que establecen nuevo mejor global | `{datos["num_nuevos_mejores"]}` |

## Pipeline Inicial

```python
{datos["pipeline_inicial"].get("code", "").strip()}
```

## Mejor Pipeline

```python
{datos["mejor_pipeline"].get("code", "").strip()}
```
"""
    ruta.write_text(texto, encoding="utf-8")


def formatear_float(valor: float | None) -> str:
    return f"{valor:.6f}" if valor is not None else "N/A"


def formatear_signo(valor: float | None) -> str:
    return f"{valor:+.6f}" if valor is not None else "N/A"


def formatear_duracion(metadatos: dict) -> str:
    duracion = metadatos.get("duration")
    segundos = metadatos.get("duration_seconds")

    if duracion and segundos is not None:
        return f"{duracion} ({float(segundos):.2f} segundos)"

    if duracion:
        return str(duracion)

    if segundos is not None:
        return f"{float(segundos):.2f} segundos"

    return "N/A"


def formatear_iteraciones(iteraciones: list[int]) -> str:
    return ", ".join(str(numero) for numero in iteraciones) if iteraciones else "None"


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as error:
        raise SystemExit(f"No se pudo generar el informe: {error}") from error
