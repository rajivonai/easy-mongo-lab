from __future__ import annotations
import subprocess
from pathlib import Path
from .config import LabConfig

def _compose(cfg: LabConfig, *args: str) -> int:
    cmd = ["docker", "compose", "-f", str(cfg.compose_file)] + list(args)
    return subprocess.run(cmd).returncode

def up(cfg: LabConfig) -> int:
    return _compose(cfg, "up", "-d", "--wait")

def down(cfg: LabConfig, volumes: bool = False) -> int:
    args = ["down"]
    if volumes:
        args += ["-v"]
    return _compose(cfg, *args)

def status(cfg: LabConfig) -> int:
    return _compose(cfg, "ps")

def import_grafana_dashboard(dashboard_id: int, port: int = 3000) -> bool:
    """Download a Grafana community dashboard by ID and import it."""
    import urllib.request, json, time
    url = f"https://grafana.com/api/dashboards/{dashboard_id}/revisions/latest/download"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            dashboard_json = json.loads(resp.read())
        payload = json.dumps({"dashboard": dashboard_json, "overwrite": True, "folderId": 0}).encode()
        req = urllib.request.Request(
            f"http://admin:admin@localhost:{port}/api/dashboards/import",
            data=payload, method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    except Exception:
        return False
