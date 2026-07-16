"""AIE CLI - Command Line Interface"""

import asyncio
import os
import sys
from pathlib import Path

import click
from dotenv import load_dotenv

load_dotenv()
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from aie.models import AnalysisRequest
from aie.output.exporter import OutputExporter
from aie.reasoning.providers import get_provider, get_default_provider, check_provider_configured
from aie.workflow.engine import WorkflowEngine
from aie.workflow.storage import Storage

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """AIE - Application Intelligence Engine

    Transform software into structured intelligence.
    """
    pass


@cli.command()
@click.argument("url")
@click.option("--max-pages", "-m", default=50, help="Maximum pages to crawl")
@click.option("--max-depth", "-d", default=3, help="Maximum crawl depth")
@click.option("--screenshots/--no-screenshots", default=True, help="Capture screenshots")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.option("--format", "-f", type=click.Choice(["markdown", "json", "html"]), default="markdown", help="Output format")
@click.option("--ai-provider", type=click.Choice(["openai", "anthropic", "minimax", "sumopod"]), help="AI provider for reasoning (default from env)")
def analyze(url, max_pages, max_depth, screenshots, output, format, ai_provider):
    """Analyze a website and generate intelligence report"""
    console.print(f"[bold blue]AIE[/bold blue] - Analyzing {url}")

    async def run_analysis():
        engine = WorkflowEngine()

        # Set AI provider if specified, otherwise use default from env
        provider = None
        if ai_provider:
            if not check_provider_configured(ai_provider):
                console.print(f"[red]✗[/red] {ai_provider} provider not configured. Set {ai_provider.upper()}_API_KEY in .env")
                sys.exit(1)
            provider = get_provider(ai_provider)
            console.print(f"[green]✓[/green] Using {ai_provider}")
        else:
            provider_name = os.getenv("DEFAULT_AI_PROVIDER")
            if provider_name:
                if not check_provider_configured(provider_name):
                    console.print(f"[red]✗[/red] {provider_name} provider not configured. Set {provider_name.upper()}_API_KEY in .env")
                    sys.exit(1)
                provider = get_provider(provider_name)
                console.print(f"[green]✓[/green] Using default provider ({provider_name})")
            else:
                console.print("[yellow]⚠[/yellow] No AI provider configured.")
                console.print("[yellow]  Set one of in .env:[/yellow]")
                console.print("[yellow]    - OPENAI_API_KEY (with DEFAULT_AI_PROVIDER=openai)[/yellow]")
                console.print("[yellow]    - ANTHROPIC_API_KEY (with DEFAULT_AI_PROVIDER=anthropic)[/yellow]")
                console.print("[yellow]    - MINIMAX_API_KEY (with DEFAULT_AI_PROVIDER=minimax)[/yellow]")
                console.print("[yellow]    - SUMOPOD_API_KEY (with DEFAULT_AI_PROVIDER=sumopod)[/yellow]")
                console.print("[yellow]  Or specify --ai-provider flag[/yellow]")
                sys.exit(1)

        engine.set_reasoning_provider(provider)

        request = AnalysisRequest(
            url=url,
            max_pages=max_pages,
            max_depth=max_depth,
            capture_screenshots=screenshots,
        )

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Analyzing...", total=None)

            async def update_progress(p: float, step: str):
                progress.update(task, description=f"{step} ({int(p * 100)}%)")

            graph, report = await engine.analyze(request, progress_callback=update_progress)

        # Save results
        storage = Storage()
        storage.save_graph(graph)
        storage.save_report(report)

        # Export
        exporter = OutputExporter()
        content = await exporter.export_report(report, format)

        if output:
            Path(output).write_text(content)
            console.print(f"[green]✓[/green] Report saved to {output}")
        else:
            console.print("\n" + content)

        # Show summary table
        table = Table(title="Analysis Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Graph ID", graph.id)
        table.add_row("Report ID", report.id)
        table.add_row("Pages", str(report.pages_discovered))
        table.add_row("Forms", str(report.forms_discovered))
        table.add_row("APIs", str(report.apis_discovered))
        table.add_row("Technologies", str(len(report.technologies)))

        console.print(table)

    asyncio.run(run_analysis())


@cli.command()
@click.option("--host", default="0.0.0.0", help="Host to bind to")
@click.option("--port", default=8000, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
def serve(host, port, reload):
    """Start the AIE REST API server"""
    console.print(f"[bold blue]AIE[/bold blue] API Server starting on {host}:{port}")

    import uvicorn
    from aie.api.routes import create_app

    app = create_app()
    uvicorn.run(app, host=host, port=port, reload=reload)


@cli.command()
@click.argument("graph_id")
@click.option("--format", "-f", type=click.Choice(["json", "mermaid", "plantuml"]), default="mermaid", help="Export format")
def export_graph(graph_id, format):
    """Export a knowledge graph"""
    storage = Storage()
    graph = storage.load_graph(graph_id)

    if not graph:
        console.print(f"[red]✗[/red] Graph {graph_id} not found")
        sys.exit(1)

    exporter = OutputExporter()
    content = asyncio.run(exporter.export_graph(graph, format))

    console.print(content)


@cli.command()
@click.option("--format", "-f", type=click.Choice(["markdown", "json", "html"]), default="markdown", help="Export format")
def list_reports(format):
    """List all saved reports"""
    storage = Storage()
    reports = storage.list_reports()

    if not reports:
        console.print("[yellow]No reports found[/yellow]")
        return

    console.print(f"[bold]Saved Reports ({len(reports)}):[/bold]")
    for report_id in reports:
        console.print(f"  • {report_id}")


@cli.command()
def list_graphs():
    """List all saved knowledge graphs"""
    storage = Storage()
    graphs = storage.list_graphs()

    if not graphs:
        console.print("[yellow]No graphs found[/yellow]")
        return

    console.print(f"[bold]Saved Graphs ({len(graphs)}):[/bold]")
    for graph_id in graphs:
        console.print(f"  • {graph_id}")


@cli.command()
def status():
    """Show AIE status and configuration"""
    table = Table(title="AIE Status")

    # Check environment
    openai_key = os.getenv("OPENAI_API_KEY", "")[:8] + "..." if os.getenv("OPENAI_API_KEY") else "Not set"
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")[:8] + "..." if os.getenv("ANTHROPIC_API_KEY") else "Not set"
    minimax_key = os.getenv("MINIMAX_API_KEY", "")[:8] + "..." if os.getenv("MINIMAX_API_KEY") else "Not set"

    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Version", "0.1.0")
    table.add_row("OPENAI_API_KEY", openai_key)
    table.add_row("ANTHROPIC_API_KEY", anthropic_key)
    table.add_row("MINIMAX_API_KEY", minimax_key)
    table.add_row("Storage Directory", str(Storage().storage_dir))

    console.print(table)


if __name__ == "__main__":
    cli()
