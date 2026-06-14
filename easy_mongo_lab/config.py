from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import yaml

COMPOSE_FILE = Path(__file__).parent.parent / "docker" / "docker-compose.yml"
DEFAULT_URI  = "mongodb://localhost:27017/lab?replicaSet=rs0"

@dataclass
class LabConfig:
    uri: str = DEFAULT_URI
    compose_file: Path = COMPOSE_FILE

def load_config(path: str = "easy-mongo-lab.yml") -> LabConfig:
    p = Path(path)
    if not p.exists():
        return LabConfig()
    data = yaml.safe_load(p.read_text()) or {}
    return LabConfig(
        uri=data.get("uri", DEFAULT_URI),
        compose_file=Path(data.get("compose_file", str(COMPOSE_FILE))),
    )
