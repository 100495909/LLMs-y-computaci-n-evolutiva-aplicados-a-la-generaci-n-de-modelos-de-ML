from __future__ import annotations

import argparse
import ast
import csv
import json
import sys
from pathlib import Path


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
    escribir_resumen(datos, ruta_resumen)

    print(f"Resumen: {ruta_resumen}")
    return 0


def leer_argumentos():
    parser = argparse.ArgumentParser(
        description="Genera summary.md para un experimento random_search."
    )
    parser.add_argument("experiment_dir", type=Path)
    parser.add_argument("--method", default="random_search")
    parser.add_argument("--name", nargs="?", const="resumen", default="resumen")
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser.parse_args()


def normalizar_nombre_informe(nombre: str | None) -> str:
    nombre_normalizado = (nombre or "").strip()
    return nombre_normalizado or "resumen"


def preparar_datos_del_informe(carpeta_experimento: Path, metodo: str) -> dict:
    metadatos = leer_json(carpeta_experimento / "experiment_metadata.json")
    if metadatos.get("method") != "random_search":
        raise RuntimeError(
            "Este experimento no es random_search. Usa generate_report_openevolve.py."
        )

    ruta_csv = carpeta_experimento / "summary.csv"
    if not ruta_csv.exists():
        raise RuntimeError("No se encontro summary.csv para el experimento random_search.")

    filas = leer_csv_dict(ruta_csv)
    if not filas:
        raise RuntimeError("summary.csv no contiene evaluaciones.")

    filas_validas = [
        fila for fila in filas
        if fila.get("status") == "ok" and fila.get("balanced_accuracy")
    ]
    if not filas_validas:
        raise RuntimeError("No se encontro ninguna evaluacion valida en summary.csv.")

    primera_fila = filas[0]
    mejor_fila = max(filas_validas, key=lambda fila: float(fila["balanced_accuracy"]))
    total_solicitado = int(
        metadatos.get("evaluations")
        or metadatos.get("iterations")
        or len(filas)
    )
    configuraciones = {
        firma_config_texto(fila.get("config", ""))
        for fila in filas
        if fila.get("config")
    }

    return {
        "metadatos": metadatos,
        "metodo": metadatos.get("method", metodo),
        "configuracion": {
            "random_seed": metadatos.get("seed"),
            "max_iterations": total_solicitado,
        },
        "pipeline_inicial": primera_fila.get("config", ""),
        "mejor_pipeline": metadatos.get("best_config") or mejor_fila.get("config", ""),
        "bac_inicial": float(primera_fila.get("balanced_accuracy", 0.0) or 0.0),
        "mejor_bac": float(mejor_fila["balanced_accuracy"]),
        "iteracion_mejor_bac": int(mejor_fila.get("iteration", 0)),
        "num_propuestas": len(filas),
        "num_propuestas_validas": len(filas_validas),
        "num_propuestas_invalidas": len(filas) - len(filas_validas),
        "num_configuraciones_distintas_con_inicial": len(configuraciones),
        "num_nuevos_mejores": contar_nuevos_mejores(filas),
        "iteraciones_sin_evaluacion": list(range(len(filas), total_solicitado)),
    }


def leer_json(ruta: Path) -> dict:
    if not ruta.exists():
        return {}
    return json.loads(ruta.read_text(encoding="utf-8-sig"))


def leer_csv_dict(ruta: Path) -> list[dict]:
    with ruta.open(newline="", encoding="utf-8-sig") as archivo:
        return list(csv.DictReader(archivo))


def contar_nuevos_mejores(filas: list[dict]) -> int:
    mejor_bac = None
    total = 0
    for fila in filas:
        if not fila.get("balanced_accuracy"):
            continue
        bac = float(fila["balanced_accuracy"])
        if mejor_bac is None or bac > mejor_bac:
            mejor_bac = bac
            total += 1
    return total


def firma_config_texto(config_texto: str) -> str:
    config = config_desde_texto(config_texto)
    if config:
        return json.dumps(config, sort_keys=True, separators=(",", ":"))
    return config_texto


def config_desde_texto(config_texto: str) -> dict | None:
    if not config_texto:
        return None
    try:
        config = ast.literal_eval(config_texto)
    except (SyntaxError, ValueError):
        return None
    return config if isinstance(config, dict) else None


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
    pipeline_inicial = formatear_pipeline(datos["pipeline_inicial"])
    mejor_pipeline = formatear_pipeline(datos["mejor_pipeline"])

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
| Iteraciones solicitadas | `{metadatos.get("evaluations", metadatos.get("iterations", configuracion.get("max_iterations", "N/A")))}` |
| Semilla | `{configuracion.get("random_seed", "N/A")}` |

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
{pipeline_inicial}
```

## Mejor Pipeline

```python
{mejor_pipeline}
```
"""
    ruta.write_text(texto, encoding="utf-8")


def formatear_pipeline(pipeline) -> str:
    if isinstance(pipeline, dict):
        return json.dumps(pipeline, indent=2, ensure_ascii=False)
    return str(pipeline).strip()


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


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as error:
        raise SystemExit(f"No se pudo generar el informe: {error}") from error
