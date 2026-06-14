from __future__ import annotations
import typer
from rich.console import Console
from . import __version__
from .config import load_config
from .local import up, down, status, import_grafana_dashboard

app = typer.Typer(name="easy-mongo-lab", help="One-command MongoDB replica set lab.", add_completion=False)
console = Console()

# Grafana dashboard IDs: MongoDB Overview (percona) + Replica Set
DASHBOARD_IDS = [7353, 2583]

@app.command()
def start(config: str = typer.Option("easy-mongo-lab.yml", "--config", "-c")) -> None:
    """Start MongoDB replica set + exporters + Prometheus + Grafana."""
    cfg = load_config(config)
    console.print("[bold]easy-mongo-lab[/] starting…")
    rc = up(cfg)
    if rc == 0:
        console.print("[green]Lab is up.[/]")
        console.print(f"  MongoDB (primary)  :  [cyan]mongodb://localhost:27017/lab?replicaSet=rs0[/]")
        console.print(f"  MongoDB (secondary):  mongodb://localhost:27018,27019/?replicaSet=rs0")
        console.print(f"  Prometheus         :  http://localhost:9090")
        console.print(f"  Grafana            :  http://localhost:3000  (admin/admin)")
    else:
        console.print("[red]Failed to start lab.[/]")
        raise typer.Exit(rc)

@app.command()
def stop(
    volumes: bool = typer.Option(False, "--volumes", "-v", help="Also remove data volumes"),
    config: str = typer.Option("easy-mongo-lab.yml", "--config", "-c"),
) -> None:
    """Stop the lab (optionally remove volumes)."""
    cfg = load_config(config)
    down(cfg, volumes=volumes)

@app.command()
def ps(config: str = typer.Option("easy-mongo-lab.yml", "--config", "-c")) -> None:
    """Show running containers."""
    cfg = load_config(config)
    status(cfg)

@app.command()
def connect(
    host: str = typer.Option("localhost", "--host", "-h"),
    port: int = typer.Option(27017, "--port", "-p"),
    db: str = typer.Option("lab", "--db", "-d"),
) -> None:
    """Open a mongosh session to the lab primary."""
    import subprocess
    uri = f"mongodb://{host}:{port}/{db}?replicaSet=rs0"
    console.print(f"[dim]Connecting to {uri}[/]")
    subprocess.run(["mongosh", uri])

@app.command()
def dashboards(port: int = typer.Option(3000, "--port")) -> None:
    """Import MongoDB Grafana dashboards (requires Grafana running)."""
    import time; time.sleep(3)
    for did in DASHBOARD_IDS:
        console.print(f"[dim]Importing dashboard {did}...[/]", end="")
        ok = import_grafana_dashboard(did, port)
        console.print(" [green]ok[/]" if ok else " [yellow]skipped[/]")
    console.print(f"\nGrafana: http://localhost:{port}  (admin/admin)")

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context, version: bool = typer.Option(False, "--version")) -> None:
    if version:
        console.print(f"easy-mongo-lab {__version__}")
        raise typer.Exit()
    if ctx.invoked_subcommand is None:
        console.print(ctx.get_help())
