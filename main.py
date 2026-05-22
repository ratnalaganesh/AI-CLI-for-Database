#!/usr/bin/env python3
"""
AI-Powered Database CLI
Main entry point for the command-line interface
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Suppress FutureWarnings to maintain clean terminal output
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from dotenv import load_dotenv
import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from rich.syntax import Syntax

from cli.core import DatabaseCLI
from cli.utils.config import load_config
from cli.utils.logger import setup_logging

# Load environment variables
load_dotenv()

console = Console()

@click.group()
@click.option('--config', '-c', help='Path to configuration file')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.pass_context
def cli(ctx, config, verbose):
    """AI-Powered Database CLI - Intelligent database operations with Google AI"""
    
    # Ensure context object exists
    ctx.ensure_object(dict)
    
    # Setup logging
    setup_logging(verbose)
    
    # Load configuration
    config_data = load_config(config)
    ctx.obj['config'] = config_data
    
    # Display welcome message
    if not ctx.invoked_subcommand:
        display_welcome()

def display_welcome():
    """Display welcome message and help"""
    welcome_text = Text()
    welcome_text.append("🤖 AI-Powered Database CLI\n", style="bold blue")
    welcome_text.append("Intelligent database operations powered by Google AI\n", style="italic")
    welcome_text.append("\nAvailable commands:\n", style="bold")
    welcome_text.append("  connect    - Connect to a database\n", style="green")
    welcome_text.append("  query      - Run natural language queries\n", style="green")
    welcome_text.append("  analyze    - Analyze and optimize SQL queries\n", style="green")
    welcome_text.append("  suggest    - Get AI-powered query suggestions\n", style="green")
    welcome_text.append("  history    - View query history\n", style="green")
    welcome_text.append("  export     - Export query results\n", style="green")
    welcome_text.append("  interactive - Start interactive mode\n", style="green")
    
    panel = Panel(welcome_text, title="Welcome", border_style="blue")
    console.print(panel)
    console.print("\nUse --help for detailed command information")

@cli.command()
@click.option('--type', '-t', 'db_type', 
              type=click.Choice(['postgresql', 'mysql', 'sqlite', 'cloudsql']),
              help='Database type')
@click.option('--host', '-h', help='Database host')
@click.option('--port', '-p', type=int, help='Database port')
@click.option('--database', '-d', help='Database name')
@click.option('--user', '-u', help='Database username')
@click.option('--password', help='Database password')
@click.option('--ssl', is_flag=True, help='Use SSL connection')
@click.pass_context
def connect(ctx, db_type, host, port, database, user, password, ssl):
    """Connect to a database"""
    try:
        cli_instance = DatabaseCLI(ctx.obj['config'])
        cli_instance.connect(db_type, host, port, database, user, password, ssl)
        console.print("✅ Successfully connected to database!", style="green")
    except Exception as e:
        console.print(f"❌ Connection failed: {str(e)}", style="red")
        sys.exit(1)

@cli.command()
@click.argument('query', required=False)
@click.option('--natural', '-n', is_flag=True, help='Treat input as natural language')
@click.option('--limit', '-l', type=int, default=100, help='Limit number of results')
@click.option('--format', '-f', 
              type=click.Choice(['table', 'json', 'csv']), 
              default='table', help='Output format')
@click.pass_context
def query(ctx, query, natural, limit, format):
    """Run SQL queries or natural language queries"""
    is_natural = False
    try:
        cli_instance = DatabaseCLI(ctx.obj['config'])
        
        if not query:
            # Interactive query mode
            query = click.prompt("Enter your query")
        
        is_natural = natural or not query.strip().upper().startswith('SELECT')
        
        if is_natural:
            # Converse in pure natural language:
            # 1. Generate SQL silently
            sql_query = cli_instance.generate_sql_from_natural_language(query)
            
            # 2. Execute SQL silently
            results, metadata = cli_instance.execute_query(sql_query, limit)
            
            # 3. Generate conversational response based on results
            response = cli_instance.ai_service.generate_conversational_response(query, results)
            
            # 4. Display conversational response beautifully
            panel = Panel(response, title="Assistant Response", border_style="green", padding=(1, 2))
            console.print(panel)
        else:
            sql_query = query
            results, metadata = cli_instance.execute_query(sql_query, limit)
            cli_instance.display_results(results, format)
        
    except Exception as e:
        if is_natural:
            try:
                # Provide natural language error message
                err_response = cli_instance.ai_service.generate_conversational_error_response(query, str(e))
                panel = Panel(err_response, title="Assistant Response", border_style="red", padding=(1, 2))
                console.print(panel)
            except Exception:
                console.print(f"❌ Error: {str(e)}", style="red")
                sys.exit(1)
        else:
            console.print(f"❌ Query failed: {str(e)}", style="red")
            sys.exit(1)

@cli.command()
@click.argument('sql_query')
@click.option('--explain', '-e', is_flag=True, help='Show query explanation')
@click.option('--optimize', '-o', is_flag=True, help='Show optimization suggestions')
@click.pass_context
def analyze(ctx, sql_query, explain, optimize):
    """Analyze and optimize SQL queries"""
    try:
        cli_instance = DatabaseCLI(ctx.obj['config'])
        analysis = cli_instance.analyze_query(sql_query, explain, optimize)
        cli_instance.display_analysis(analysis)
        
    except Exception as e:
        console.print(f"❌ Analysis failed: {str(e)}", style="red")
        sys.exit(1)

@cli.command()
@click.argument('intent')
@click.option('--tables', '-t', help='Comma-separated list of tables to consider')
@click.pass_context
def suggest(ctx, intent, tables):
    """Get AI-powered query suggestions"""
    try:
        cli_instance = DatabaseCLI(ctx.obj['config'])
        suggestions = cli_instance.get_query_suggestions(intent, tables)
        cli_instance.display_suggestions(suggestions)
        
    except Exception as e:
        console.print(f"❌ Suggestion generation failed: {str(e)}", style="red")
        sys.exit(1)

@cli.command()
@click.option('--limit', '-l', type=int, default=10, help='Number of recent queries to show')
@click.option('--clear', '-c', is_flag=True, help='Clear query history')
@click.pass_context
def history(ctx, limit, clear):
    """View or manage query history"""
    try:
        cli_instance = DatabaseCLI(ctx.obj['config'])
        
        if clear:
            cli_instance.clear_history()
            console.print("✅ Query history cleared!", style="green")
        else:
            history_data = cli_instance.get_query_history(limit)
            cli_instance.display_history(history_data)
            
    except Exception as e:
        console.print(f"❌ History operation failed: {str(e)}", style="red")
        sys.exit(1)

@cli.command()
@click.argument('query_id', required=False)
@click.option('--format', '-f', 
              type=click.Choice(['csv', 'json', 'excel']), 
              default='csv', help='Export format')
@click.option('--output', '-o', help='Output file path')
@click.pass_context
def export(ctx, query_id, format, output):
    """Export query results"""
    try:
        cli_instance = DatabaseCLI(ctx.obj['config'])
        
        if not query_id:
            query_id = click.prompt("Enter query ID to export")
        
        if not output:
            output = f"query_results_{query_id}.{format}"
        
        cli_instance.export_results(query_id, format, output)
        console.print(f"✅ Results exported to {output}", style="green")
        
    except Exception as e:
        console.print(f"❌ Export failed: {str(e)}", style="red")
        sys.exit(1)

@cli.command()
@click.pass_context
def interactive(ctx):
    """Start interactive mode"""
    try:
        cli_instance = DatabaseCLI(ctx.obj['config'])
        cli_instance.start_interactive_mode()
        
    except KeyboardInterrupt:
        console.print("\n👋 Goodbye!", style="blue")
    except Exception as e:
        console.print(f"❌ Interactive mode failed: {str(e)}", style="red")
        sys.exit(1)

if __name__ == '__main__':
    cli() 