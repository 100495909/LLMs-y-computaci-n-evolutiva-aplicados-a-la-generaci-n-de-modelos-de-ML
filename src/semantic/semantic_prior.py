import json
import os
import re
import urllib.error
import urllib.request


PRIOR_SYSTEM_MESSAGE = (
    "You generate concise JSON guidance for AutoML pipeline evolution."
)


def generate_semantic_prior(dataset_profile, search_space, config_path):
    """
    Pide al LLM una interpretacion previa del dataset
    Devuelve recomendaciones estructuradas para enriquecer el prompt de OpenEvolve
    """
    llm_config = read_llm_config(config_path)
    prompt = build_prior_prompt(dataset_profile, search_space)
    llm_response = call_llm(llm_config, prompt)
    prior = parse_json_response(llm_response)
    return clean_prior_with_search_space(prior, search_space)


def read_llm_config(config_path):
    """ Lee del YAML la misma configuracion LLM que usara OpenEvolve. """
    config_text = open(config_path, encoding="utf-8").read()

    api_base = read_yaml_value(config_text, "api_base")
    api_key = read_yaml_value(config_text, "api_key")
    model = read_first_model_name(config_text)
    temperature = float(read_yaml_value(config_text, "temperature", default="0.2"))
    max_tokens = int(read_yaml_value(config_text, "max_tokens", default="1200"))
    timeout = int(read_yaml_value(config_text, "timeout", default="120"))

    api_key = resolve_env_variable(api_key)
    if not api_key:
        raise RuntimeError("No se ha encontrado la API key para generar el prior semantico.")

    return {
        "api_base": api_base.rstrip("/"),
        "api_key": api_key,
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "timeout": timeout,
    }


def build_prior_prompt(dataset_profile, search_space):
    """ Construye el mensaje que pide al LLM recomendaciones en JSON """
    return (
        "You are helping an AutoML evolutionary system before the evolution starts.\n"
        "Infer a semantic prior from the dataset profile and the allowed search space.\n\n"
        "Rules:\n"
        "- Use only options that appear in the provided search space.\n"
        "- Do not invent models, preprocessing steps, or hyperparameters.\n"
        "- Treat recommendations as guidance, not as mandatory constraints.\n"
        "- Return only valid JSON, with no markdown.\n\n"
        "Return this JSON structure:\n"
        "{\n"
        '  "interpretation": "short description",\n'
        '  "recommended_models": ["model_name"],\n'
        '  "discouraged_models": ["model_name"],\n'
        '  "recommended_preprocessing": {\n'
        '    "imputer": ["value"],\n'
        '    "scaler": ["value"],\n'
        '    "encoder": ["value"],\n'
        '    "transformation": ["value"],\n'
        '    "feature_selection": ["value"]\n'
        "  },\n"
        '  "mutation_guidance": ["short actionable guidance"]\n'
        "}\n\n"
        f"Dataset profile:\n{json.dumps(dataset_profile, indent=2)}\n\n"
        f"Allowed search space:\n{json.dumps(make_json_safe(search_space), indent=2)}"
    )


def call_llm(llm_config, prompt):
    """ Llama al proveedor configurado usando el formato OpenAI-compatible """
    request_url = f"{llm_config['api_base']}/chat/completions"
    request_body = {
        "model": llm_config["model"],
        "messages": [
            {"role": "system", "content": PRIOR_SYSTEM_MESSAGE},
            {"role": "user", "content": prompt},
        ],
        "temperature": llm_config["temperature"],
        "max_tokens": llm_config["max_tokens"],
    }

    request = urllib.request.Request(
        request_url,
        data=json.dumps(request_body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {llm_config['api_key']}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=llm_config["timeout"]) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        error_detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Error llamando al LLM para el prior semantico: {error_detail}"
        ) from exc

    return response_data["choices"][0]["message"]["content"]


def parse_json_response(llm_response):
    """ Convierte la respuesta del LLM en JSON, aunque venga envuelta en markdown """
    clean_response = llm_response.strip()
    clean_response = remove_markdown_code_block(clean_response)

    try:
        return json.loads(clean_response)
    except json.JSONDecodeError:
        return extract_first_json_object(clean_response)


def remove_markdown_code_block(text):
    if not text.startswith("```"):
        return text

    text = re.sub(r"^```(?:json)?\s*", "", text)
    return re.sub(r"\s*```$", "", text)


def extract_first_json_object(text):
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise ValueError("El LLM no ha devuelto un JSON valido para el prior semantico.")
    return json.loads(match.group(0))


def clean_prior_with_search_space(prior, search_space):
    """ Filtra la respuesta del LLM para eliminar opciones no permitidas """
    if not isinstance(prior, dict):
        raise ValueError("El prior semantico debe ser un objeto JSON.")

    return {
        "interpretation": str(prior.get("interpretation", "")).strip(),
        "recommended_models": filter_allowed_models(
            prior.get("recommended_models", []),
            search_space,
        ),
        "discouraged_models": filter_allowed_models(
            prior.get("discouraged_models", []),
            search_space,
        ),
        "recommended_preprocessing": filter_allowed_preprocessing(
            prior.get("recommended_preprocessing", {}),
            search_space,
        ),
        "mutation_guidance": normalize_guidance(prior.get("mutation_guidance", [])),
    }


def filter_allowed_models(model_names, search_space):
    allowed_models = set(search_space["models"])
    return [
        model_name
        for model_name in model_names
        if model_name in allowed_models
    ]


def filter_allowed_preprocessing(recommended_preprocessing, search_space):
    if not isinstance(recommended_preprocessing, dict):
        recommended_preprocessing = {}

    allowed_values_by_step = {
        "imputer": set(search_space["imputer"]),
        "scaler": set(search_space["scaler"]),
        "encoder": set(search_space["encoder"]),
        "transformation": set(search_space["transformation"]),
        "feature_selection": set(search_space["feature_selection"]),
    }

    clean_recommendations = {}
    for step_name, allowed_values in allowed_values_by_step.items():
        recommended_values = recommended_preprocessing.get(step_name, [])
        clean_recommendations[step_name] = [
            value
            for value in recommended_values
            if value in allowed_values
        ]

    return clean_recommendations


def normalize_guidance(guidance):
    """ Asegura que los consejos del LLM sean una lista corta de textos """
    if isinstance(guidance, str):
        guidance = [guidance]

    if not isinstance(guidance, list):
        return []

    return [str(item) for item in guidance][:8]


def read_yaml_value(config_text, key, default=None):
    """ Lee un valores del yaml para obtener la configuración del LLM """
    match = re.search(rf"^\s*{re.escape(key)}:\s*(.+?)\s*$", config_text, flags=re.MULTILINE)
    if match:
        return match.group(1).strip().strip('"').strip("'")

    if default is not None:
        return default

    raise ValueError(f"No se ha encontrado {key} en la configuracion.")


def read_first_model_name(config_text):
    """ Lee el primer modelo definido en la seccion llm.models """
    match = re.search(
        r"models:\s*\n\s*-\s*name:\s*(.+?)\s*$",
        config_text,
        flags=re.MULTILINE,
    )
    if not match:
        raise ValueError("No se ha encontrado ningun modelo LLM en la configuracion.")

    return match.group(1).strip().strip('"').strip("'")


def resolve_env_variable(value):
    """ Convierte ${API_KEY} en el valor real de la variable de entorno """
    match = re.fullmatch(r"\$\{([^}]+)\}", value)
    if match:
        return os.environ.get(match.group(1), "")

    return value


def make_json_safe(value):
    """ Convierte tuplas del search space a listas para poder serializarlas """
    if isinstance(value, dict):
        return {key: make_json_safe(item) for key, item in value.items()}

    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]

    return value
