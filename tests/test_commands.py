from src.commands import command_for_label, destination_for_label


def test_report_class_mapping():
    assert command_for_label("food waste") == "a"
    assert command_for_label("paper") == "b"
    assert command_for_label("metal") == "c"
    assert command_for_label("plastic cover") == "d"


def test_label_normalization():
    assert command_for_label(" Plastic_Cover ") == "d"


def test_unknown_label_requires_review():
    assert command_for_label("battery") is None
    assert destination_for_label("battery") == "Manual review"
