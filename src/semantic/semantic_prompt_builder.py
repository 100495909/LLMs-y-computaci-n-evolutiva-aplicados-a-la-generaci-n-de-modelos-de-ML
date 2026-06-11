import json
from pathlib import Path


def build_semantic_config(base_config_path, output_dir, dataset_profile, semantic_prior):
    """ Crea una copia de la config original con un prompt enriquecido que se pasará a OpenEvolve """
    base_config_text = Path(base_config_path).read_text(encoding="utf-8")
    original_system_message = extract_system_message(base_config_text)
    enriched_system_message = build_enriched_system_message(
        original_system_message,
        dataset_profile,
        semantic_prior,
    )

    generated_config_text = replace_system_message(
        base_config_text,
        enriched_system_message,
    )

    generated_config_path = Path(output_dir) / "config.semantic.generated.yaml"
    generated_config_path.write_text(generated_config_text, encoding="utf-8")
    return str(generated_config_path)


def build_enriched_system_message(base_prompt, dataset_profile, semantic_prior):
    """ Une el prompt original con el perfil del dataset y el prior semantico """
    return (
        f"{base_prompt.rstrip()}\n\n"
        "Additional dataset context for this run:\n"
        "The following profile was computed deterministically before evolution. "
        "Use it as guidance when mutating pipeline configurations, while still "
        "respecting the allowed search space exactly.\n\n"
        "Dataset profile:\n"
        f"{json.dumps(dataset_profile, indent=2)}\n\n"
        "Semantic prior inferred from the dataset profile:\n"
        f"{json.dumps(semantic_prior, indent=2)}\n\n"
        "Use the semantic prior to make more informed mutations, but keep exploring "
        "alternative valid configurations when previous results suggest they may improve "
        "balanced_accuracy."
    )


def extract_system_message(config_text):
    """ Extrae el bloque prompt.system_message del YAML """
    lines = config_text.splitlines()
    start = find_system_message_line(lines)
    system_message_lines = []

    for line in lines[start + 1:]:
        if has_reached_next_yaml_field(line):
            break
        system_message_lines.append(remove_yaml_indentation(line))

    return "\n".join(system_message_lines).rstrip()


def replace_system_message(config_text, new_system_message):
    """ Sustituye prompt.system_message por el nuevo mensaje enriquecido """
    lines = config_text.splitlines()
    start = find_system_message_line(lines)
    end = find_system_message_end(lines, start)

    replacement_lines = ["  system_message: |"]
    for line in new_system_message.splitlines():
        replacement_lines.append(f"    {line}" if line else "")

    return "\n".join(lines[:start] + replacement_lines + lines[end:]) + "\n"


def find_system_message_line(lines):
    for index, line in enumerate(lines):
        if line.strip() == "system_message: |":
            return index

    raise ValueError("No se ha encontrado prompt.system_message en la configuracion.")


def find_system_message_end(lines, start):
    end = start + 1

    while end < len(lines):
        if has_reached_next_yaml_field(lines[end]):
            break
        end += 1

    return end


def has_reached_next_yaml_field(line):
    """ Detecta el siguiente campo YAML al mismo nivel que system_message """
    return bool(line.strip()) and count_indent(line) <= 2


def remove_yaml_indentation(line):
    """ Quita los cuatro espacios del bloque literal YAML """
    if line.startswith("    "):
        return line[4:]

    return ""


def count_indent(line):
    return len(line) - len(line.lstrip(" "))
