"""
CLI interface for CCode with rich formatting and cursor-like appearance
"""

import asyncio
import sys
from typing import Optional, List, Dict, Any
from pathlib import Path
import typer
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich.live import Live
from rich.spinner import Spinner
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.layout import Layout
from rich.align import Align
from rich import box
import json

from .config import ConfigManager, Config
from .api_manager import APIManager, APIError, RateLimitError
from .agent import CCodeAgent

app = typer.Typer(
    name="ccode",
    help="CCode - A powerful CLI agent with multi-API support",
    rich_markup_mode="rich"
)

console = Console()

class CCodeCLI:
    """Main CLI class for CCode"""
    
    def __init__(self):
        self.config_manager = ConfigManager()
        self.config = self.config_manager.get_config()
        self.api_manager = APIManager(self.config)
        self.agent = CCodeAgent(self.api_manager, self.config)
        self.conversation_history: List[Dict[str, str]] = []
    
    def display_welcome(self):
        """Display welcome message"""
        welcome_text = Text()
        welcome_text.append("🚀 ", style="bold blue")
        welcome_text.append("CCode", style="bold white")
        welcome_text.append(" - Enhanced AI Agent", style="bold green")
        
        subtitle = Text("Multi-API support • Gemini Cycling • Advanced Capabilities", style="dim")
        
        console.print()
        console.print(Align.center(welcome_text))
        console.print(Align.center(subtitle))
        console.print()
    
    def display_status(self):
        """Display current configuration status"""
        table = Table(title="🔧 Configuration Status", box=box.ROUNDED)
        table.add_column("Provider", style="cyan", no_wrap=True)
        table.add_column("Status", style="green")
        table.add_column("Models", style="yellow")
        table.add_column("RPM Limit", style="magenta")
        
        # Gemini status
        if self.config.gemini.apis:
            gemini_count = len([api for api in self.config.gemini.apis if api.enabled])
            table.add_row(
                "Gemini",
                f"✅ {gemini_count} APIs configured",
                "gemini-pro",
                f"{self.config.gemini.apis[0].rpm_limit if self.config.gemini.apis else 'N/A'}"
            )
        else:
            table.add_row("Gemini", "❌ Not configured", "-", "-")
        
        # OpenAI status
        if self.config.openai and self.config.openai.enabled:
            table.add_row(
                "OpenAI",
                "✅ Configured",
                self.config.openai.model or "gpt-4",
                str(self.config.openai.rpm_limit or 500)
            )
        else:
            table.add_row("OpenAI", "❌ Not configured", "-", "-")
        
        # Anthropic status
        if self.config.anthropic and self.config.anthropic.enabled:
            table.add_row(
                "Anthropic",
                "✅ Configured",
                self.config.anthropic.model or "claude-3-sonnet",
                str(self.config.anthropic.rpm_limit or 50)
            )
        else:
            table.add_row("Anthropic", "❌ Not configured", "-", "-")
        
        console.print(table)
        console.print()
    
    async def interactive_chat(self):
        """Start interactive chat session"""
        self.display_welcome()
        self.display_status()
        
        console.print(Panel(
            "[bold green]💬 Interactive Chat Mode[/bold green]\n"
            "Type your message and press Enter. Use 'exit' to quit, 'clear' to clear history.",
            title="Chat",
            border_style="green"
        ))
        
        while True:
            try:
                user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]")
                
                if user_input.lower() in ['exit', 'quit', 'q']:
                    console.print("\n[bold green]👋 Goodbye![/bold green]")
                    break
                
                if user_input.lower() == 'clear':
                    self.conversation_history = []
                    console.print("[yellow]Conversation history cleared.[/yellow]")
                    continue
                
                if user_input.lower().startswith('/'):
                    await self.handle_command(user_input)
                    continue
                
                if not user_input.strip():
                    continue
                
                # Add user message to history
                self.conversation_history.append({
                    "role": "user",
                    "content": user_input
                })
                
                # Generate response
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console,
                    transient=True
                ) as progress:
                    task = progress.add_task("🤖 Thinking...", total=None)
                    
                    try:
                        response = await self.agent.generate_response(
                            self.conversation_history,
                            stream=False
                        )
                        
                        # Add assistant response to history
                        self.conversation_history.append({
                            "role": "assistant",
                            "content": response
                        })
                        
                        # Display response
                        self.display_response(response)
                        
                    except APIError as e:
                        console.print(f"[bold red]❌ API Error:[/bold red] {e}")
                    except Exception as e:
                        console.print(f"[bold red]❌ Error:[/bold red] {e}")
            
            except KeyboardInterrupt:
                console.print("\n[yellow]Use 'exit' to quit.[/yellow]")
            except EOFError:
                console.print("\n[bold green]👋 Goodbye![/bold green]")
                break
    
    async def handle_command(self, command: str):
        """Handle special commands"""
        parts = command[1:].split()
        cmd = parts[0].lower()
        
        if cmd == "help":
            self.show_help()
        elif cmd == "config":
            await self.show_config()
        elif cmd == "status":
            self.display_status()
        elif cmd == "clear":
            self.conversation_history = []
            console.print("[yellow]Conversation history cleared.[/yellow]")
        elif cmd == "history":
            self.show_history()
        elif cmd == "save":
            if len(parts) > 1:
                await self.save_conversation(parts[1])
            else:
                console.print("[red]Usage: /save <filename>[/red]")
        elif cmd == "load":
            if len(parts) > 1:
                await self.load_conversation(parts[1])
            else:
                console.print("[red]Usage: /load <filename>[/red]")
        else:
            console.print(f"[red]Unknown command: {cmd}[/red]")
    
    def show_help(self):
        """Show help information"""
        help_text = """
[bold cyan]Available Commands:[/bold cyan]

[bold]/help[/bold] - Show this help message
[bold]/config[/bold] - Show current configuration
[bold]/status[/bold] - Show API status
[bold]/clear[/bold] - Clear conversation history
[bold]/history[/bold] - Show conversation history
[bold]/save <filename>[/bold] - Save conversation to file
[bold]/load <filename>[/bold] - Load conversation from file
[bold]/exit[/bold] - Exit the program

[bold cyan]Special Features:[/bold cyan]
• Multi-API support with automatic failover
• Gemini API cycling for rate limit management
• Rich formatting and syntax highlighting
• Conversation history management
• Code execution and analysis
        """
        console.print(Panel(help_text, title="Help", border_style="blue"))
    
    async def show_config(self):
        """Show current configuration"""
        config_data = {
            "Default Provider": self.config.default_provider,
            "Max Context Length": self.config.max_context_length,
            "Output Format": self.config.output_format,
            "Theme": self.config.theme,
            "Gemini APIs": len(self.config.gemini.apis),
            "OpenAI": "Configured" if self.config.openai else "Not configured",
            "Anthropic": "Configured" if self.config.anthropic else "Not configured"
        }
        
        table = Table(title="⚙️ Configuration", box=box.ROUNDED)
        table.add_column("Setting", style="cyan")
        table.add_column("Value", style="green")
        
        for key, value in config_data.items():
            table.add_row(key, str(value))
        
        console.print(table)
    
    def show_history(self):
        """Show conversation history"""
        if not self.conversation_history:
            console.print("[yellow]No conversation history.[/yellow]")
            return
        
        console.print(Panel(
            f"[bold]Conversation History ({len(self.conversation_history)} messages)[/bold]",
            border_style="blue"
        ))
        
        for i, msg in enumerate(self.conversation_history, 1):
            role = msg["role"]
            content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
            
            if role == "user":
                console.print(f"[bold cyan]{i}. You:[/bold cyan] {content}")
            else:
                console.print(f"[bold green]{i}. Assistant:[/bold green] {content}")
    
    async def save_conversation(self, filename: str):
        """Save conversation to file"""
        try:
            filepath = Path(filename)
            with open(filepath, 'w') as f:
                json.dump(self.conversation_history, f, indent=2)
            console.print(f"[green]Conversation saved to {filename}[/green]")
        except Exception as e:
            console.print(f"[red]Error saving conversation: {e}[/red]")
    
    async def load_conversation(self, filename: str):
        """Load conversation from file"""
        try:
            filepath = Path(filename)
            if not filepath.exists():
                console.print(f"[red]File {filename} not found[/red]")
                return
            
            with open(filepath, 'r') as f:
                self.conversation_history = json.load(f)
            console.print(f"[green]Conversation loaded from {filename}[/green]")
        except Exception as e:
            console.print(f"[red]Error loading conversation: {e}[/red]")
    
    def display_response(self, response: str):
        """Display AI response with rich formatting"""
        # Check if response contains code
        if "```" in response:
            # Parse and display with syntax highlighting
            lines = response.split('\n')
            in_code_block = False
            current_code = []
            language = ""
            
            for line in lines:
                if line.strip().startswith('```'):
                    if in_code_block:
                        # End of code block
                        if current_code:
                            code_text = '\n'.join(current_code)
                            syntax = Syntax(code_text, language, theme="monokai", line_numbers=True)
                            console.print(syntax)
                        current_code = []
                        in_code_block = False
                    else:
                        # Start of code block
                        language = line.strip()[3:].strip() or "text"
                        in_code_block = True
                elif in_code_block:
                    current_code.append(line)
                else:
                    # Regular text - display as markdown
                    if line.strip():
                        markdown = Markdown(line)
                        console.print(markdown)
        else:
            # No code blocks, display as markdown
            markdown = Markdown(response)
            console.print(markdown)

# CLI Commands
@app.command()
def chat():
    """Start interactive chat session"""
    cli = CCodeCLI()
    asyncio.run(cli.interactive_chat())

@app.command()
def config():
    """Show configuration"""
    cli = CCodeCLI()
    asyncio.run(cli.show_config())

@app.command()
def status():
    """Show API status"""
    cli = CCodeCLI()
    cli.display_status()

@app.command()
def setup():
    """Setup CCode configuration"""
    console.print(Panel(
        "[bold green]🔧 CCode Setup[/bold green]\n\n"
        "This will help you configure CCode with your API keys.\n"
        "You can also set environment variables instead:\n\n"
        "[cyan]GEMINI_API_KEY[/cyan] - Your Gemini API key\n"
        "[cyan]GEMINI_API_KEY_1, GEMINI_API_KEY_2, ...[/cyan] - Multiple Gemini keys for cycling\n"
        "[cyan]OPENAI_API_KEY[/cyan] - Your OpenAI API key\n"
        "[cyan]ANTHROPIC_API_KEY[/cyan] - Your Anthropic API key",
        title="Setup",
        border_style="green"
    ))
    
    if Confirm.ask("Do you want to configure API keys now?"):
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        # Configure Gemini
        if Confirm.ask("Configure Gemini API?"):
            api_key = Prompt.ask("Enter Gemini API key", password=True)
            rpm_limit = int(Prompt.ask("Enter RPM limit", default="60"))
            
            config.gemini.apis = [{
                "name": "gemini-default",
                "api_key": api_key,
                "rpm_limit": rpm_limit,
                "enabled": True
            }]
        
        # Configure OpenAI
        if Confirm.ask("Configure OpenAI API?"):
            api_key = Prompt.ask("Enter OpenAI API key", password=True)
            model = Prompt.ask("Enter model", default="gpt-4")
            rpm_limit = int(Prompt.ask("Enter RPM limit", default="500"))
            
            config.openai = {
                "name": "openai",
                "api_key": api_key,
                "model": model,
                "rpm_limit": rpm_limit,
                "enabled": True
            }
        
        # Configure Anthropic
        if Confirm.ask("Configure Anthropic API?"):
            api_key = Prompt.ask("Enter Anthropic API key", password=True)
            model = Prompt.ask("Enter model", default="claude-3-sonnet-20240229")
            rpm_limit = int(Prompt.ask("Enter RPM limit", default="50"))
            
            config.anthropic = {
                "name": "anthropic",
                "api_key": api_key,
                "model": model,
                "rpm_limit": rpm_limit,
                "enabled": True
            }
        
        config_manager.save_config(config)
        console.print("[green]✅ Configuration saved![/green]")

@app.command()
def version():
    """Show version information"""
    from . import __version__
    console.print(f"CCode version {__version__}")

if __name__ == "__main__":
    app()