"""Waste-class mapping and command generation."""

CLASS_TO_COMMAND = {
    "food waste": "a",
    "paper": "b",
    "metal": "c",
    "plastic cover": "d",
}

COMMAND_TO_DESTINATION = {
    "a": "Biodegradable",
    "b": "Non-biodegradable / recyclable",
    "c": "Non-biodegradable / recyclable",
    "d": "Non-biodegradable / recyclable",
}


def normalize_label(label: str) -> str:
    return " ".join(str(label).strip().lower().replace("_", " ").split())


def command_for_label(label: str):
    return CLASS_TO_COMMAND.get(normalize_label(label))


def destination_for_label(label: str) -> str:
    command = command_for_label(label)
    return COMMAND_TO_DESTINATION.get(command, "Manual review")
