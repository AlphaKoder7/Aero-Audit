import typer
from pathlib import Path
from typing import Annotated, Optional
from rich.console import Console
from rich.table import Table

from processor import (
    generate_dummy_data,
    validate_folder,
    results_to_dataframe,
    load_config,
)

app = typer.Typer()
console = Console()

@app.command("generate-data")
def generate_data(
    destination: Annotated[
        Path, 
        typer.Option("--dest", "-d", help="Folder to store data")
    ] = Path("./data"),
    rows: Annotated[
        int, 
        typer.Option(help="Rows per file")
    ] = 120,
    config_file: Annotated[
        Path,
        typer.Option("--config", help="Path to rules.yaml")
    ] = Path("./rules.yaml"),
):
    config = load_config(config_file)
    created_files = generate_dummy_data(destination, config=config, rows=rows)
    console.print(f"[green]Created {len(created_files)} files in {destination.resolve()}[/]")

@app.command()
def validate(
    # 1. The Folder Argument
    folder: Annotated[
        Path, 
        typer.Argument(exists=True, help="Folder to validate")
    ] = Path("./data"),
    
    # 2. The Output Option (Fixed)
    # We use Annotated to strictly tell Typer: "This is an Option, not a Flag"
    output: Annotated[
        Optional[str], 
        typer.Option("--output", "-o", help="Export .csv or .json", is_flag=False)
    ] = None,
    config_file: Annotated[
        Path,
        typer.Option("--config", help="Path to rules.yaml")
    ] = Path("./rules.yaml"),
):
    config = load_config(config_file)
    results = validate_folder(folder, config=config)

    if not results:
        console.print(f"[yellow]No CSV files found in {folder.resolve()}[/]")
        raise typer.Exit(0)

    # --- Draw Table ---
    table = Table(title="SimValidator Results")
    table.add_column("Filename", style="cyan")
    table.add_column("Status", justify="center")
    table.add_column("Avg Power (kW)", justify="right")

    failures = 0
    for result in results:
        status_style = "green" if result.status_label() == "PASS" else "red"
        if result.status_label() != "PASS":
            failures += 1
        
        avg = "-"
        if result.average_power is not None:
            avg = f"{result.average_power:,.2f}"
            
        table.add_row(result.filename, f"[{status_style}]{result.status_label()}[/]", avg)

    console.print(table)

    # --- Export Logic ---
    if output:
        df = results_to_dataframe(results)
        out_path = Path(output)
        # Create parent directory if it doesn't exist
        out_path.parent.mkdir(parents=True, exist_ok=True)
        
        ext = out_path.suffix.lower()
        if ext == ".csv":
            df.to_csv(out_path, index=False)
        elif ext == ".json":
            df.to_json(out_path, orient="records", indent=2)
        else:
            console.print("[red]Unsupported format. Use .csv or .json[/]")
            raise typer.Exit(1)
            
        console.print(f"[green]Exported to {out_path.resolve()}[/]")

    if failures:
        console.print(f"[red]{failures} file(s) failed validation.[/]")
        raise typer.Exit(1)
    
    console.print("[green]All files passed validation.[/]")

if __name__ == "__main__":
    app()