from pathlib import Path
import yaml


def test_config_has_required_fields():
    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    assert "model_path" in config
    assert 0 < config["confidence_threshold"] < 1
    assert config["serial"]["baudrate"] == 9600
