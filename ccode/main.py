"""
Main entry point for CCode CLI
"""

import sys
import asyncio
from typing import Optional
import typer
from rich.console import Console

from .cli import app

console = Console()

def main():
    """Main entry point for CCode"""
    try:
        app()
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()