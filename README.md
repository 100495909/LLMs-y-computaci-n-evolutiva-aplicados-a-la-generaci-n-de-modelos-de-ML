# LLMs y computación evolutiva aplicados a la generación de modelos de aprendizaje automático

Proyecto para ejecutar experimentos de AutoML con OpenEvolve y un baseline de Random Search sobre los datasets `adult` y `student`.

El protocolo usa una particion fija `train/test` estratificada con `test_size=0.2` y `random_state=42`. Durante la busqueda solo se usa `train`; el conjunto `test` se evalua una unica vez al final con la mejor pipeline encontrada.


---

## Configuración del entorno

Para configurar el entorno en sistema operativo Windows:
```bash
python -m venv .venv
.venv\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt
```

<br>
Crea tu archivo de variables de entorno para guardar las API keys de los LLM:
```bash
cp .env.example .env
```

Dentro del archivo .env sustituye <api_key> por tu clave del proveedor LLM que vayas a usar.
```
GROQ_API_KEY=api_key
GEMINI_API_KEY=api_key
DEEPSEEK_API_KEY=api_key
```
---

## Ejecucion de experimentos definidos

Los experimentos predefinidos en la memoria del trabajo de cara al analisis del comportamiento del modelo se encuentran en:

```text
experiments\experiment_queues
```

Se pueden lanzar directamente desde PowerShell. Por ejemplo:

```powershell
.\experiments\experiment_queues\generated_default_student.ps1
```

Otros scripts disponibles:

```text
generated_default_adult.ps1
generated_default_student.ps1
generated_random_adult.ps1
generated_random_student.ps1
generated_variating_initial_program_adult.ps1
generated_variating_initial_program_student.ps1
```

---

## Ejecución de un experimento en OpenEvolve

Ejecucion basica:
```bash
.\.venv\Scripts\python.exe run.py --dataset adult         
```

Flags principales:

| Flag | Obligatoriedad | Descripcion |
|---|---|---|
| `--dataset`| Obligatorio | Dataset: `adult` o `student`. |
| `--iterations` | Opcional | Numero de iteraciones. |
| `--config` | Opcional | Ruta a configuracion YAML de OpenEvolve. |
| `--output-dir`| Opcional | Ruta a carpeta donde guardar resultados. |
| `--create-run-dir` | Opcional | Crea una subcarpeta automatica para la ejecucion. |
| `--initial-program` | Opcional | Ruta a pipeline inicial. |
| `--semantic` | Opcional | Activa la variante semantica. |


---

## Ejecución de un experimento en Random Search

```powershell
.\.venv\Scripts\python.exe src\baselines\random_search_baseline.py --dataset adult --evaluations 50 --seed 42 --output-dir experiments\random\adult --create-run-dir
```

Flags principales:

| Flag | Descripcion |
|---|---|
| `--dataset` | Dataset: `adult` o `student`. Obligatorio. |
| `--evaluations` | Numero de configuraciones a evaluar. |
| `--seed` | Semilla de la busqueda aleatoria. |
| `--output-dir` | Carpeta donde guardar resultados. |
| `--create-run-dir` | Crea una subcarpeta automatica para la ejecucion. |
| `--timeout` | Tiempo maximo por evaluacion en segundos. |

---

## Reportes

Reporte de OpenEvolve:

```powershell
.\.venv\Scripts\python.exe generate_report_openevolve.py <carpeta_experimento>
```

Reporte de Random Search:

```powershell
.\.venv\Scripts\python.exe generate_report_random.py <carpeta_experimento>
```

Opcionalmente se puede indicar carpeta de salida:

```powershell
--output-dir <carpeta_salida>
```

## Resultados

Cada experimento guarda un `experiment_metadata.json` con informacion del dataset, del split `train/test`, metricas de busqueda en `train_metrics` y metricas finales en `test_metrics`.

OpenEvolve genera reportes con:

```text
summary.md
iterations.csv
```

Random Search genera:

```text
summary.csv
```


