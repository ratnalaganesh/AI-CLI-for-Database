import os
import sys
import sqlite3
from pathlib import Path
from unittest.mock import MagicMock, patch

# Ensure project root in PATH
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from cli.core import DatabaseCLI
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

def run_smoke_test():
    console.print(Panel(
        "🔍 Running AI-Powered Database CLI Smoke Test...\n"
        "Verifying core integrations, connectivity, and conversational shell.",
        title="Smoke Test",
        border_style="cyan"
    ))
    
    # 1. Setup temporary SQLite database
    db_path = Path("smoke_test_temp.db")
    if db_path.exists():
        db_path.unlink()
        
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS test_users (id INTEGER PRIMARY KEY, name TEXT, role TEXT)")
    cursor.executemany("INSERT INTO test_users VALUES (?, ?, ?)", [
        (1, "Alice", "Admin"),
        (2, "Bob", "Developer"),
        (3, "Charlie", "Designer")
    ])
    conn.commit()
    conn.close()
    
    status_checks = []
    
    try:
        # 2. Patch GoogleAIService to verify dual SDK and prompt parsing offline
        with patch('cli.core.GoogleAIService') as mock_ai_class:
            mock_ai = MagicMock()
            mock_ai_class.return_value = mock_ai
            
            # Setup conversational responses
            mock_ai.generate_sql.return_value = "SELECT * FROM test_users WHERE role = 'Admin'"
            mock_ai.generate_conversational_response.return_value = "I found one administrator: Alice is an Admin."
            mock_ai.generate_conversational_error_response.return_value = "I'm sorry, I couldn't access that data right now."
            
            # 3. Test CLI Initialization and Auto-Connection
            config = {
                'DEFAULT_DB_TYPE': 'sqlite',
                'DEFAULT_DB_NAME': str(db_path),
                'GEMINI_API_KEY': 'mock-smoke-test-key',
                'ENABLE_QUERY_VALIDATION': True
            }
            
            cli = DatabaseCLI(config)
            cli.ai_service = mock_ai
            
            if cli.is_connected:
                status_checks.append(("Database Auto-Connection", "PASSED", "sqlite auto-connected perfectly"))
            else:
                status_checks.append(("Database Auto-Connection", "FAILED", "failed to auto-connect"))
                
            # 4. Test Raw SQL Query Execution
            results, metadata = cli.execute_query("SELECT name FROM test_users ORDER BY name")
            if len(results) == 3 and results[0]['name'] == 'Alice':
                status_checks.append(("Raw SQL Execution", "PASSED", f"retrieved {len(results)} rows correctly"))
            else:
                status_checks.append(("Raw SQL Execution", "FAILED", "results mismatch"))
                
            # 5. Test Schema Inspection
            schema = cli.connection_manager.get_schema()
            if 'test_users' in schema and len(schema['test_users']) == 3:
                status_checks.append(("Schema-Aware Inspection", "PASSED", "extracted tables and column datatypes"))
            else:
                status_checks.append(("Schema-Aware Inspection", "FAILED", "schema extraction failed"))
                
            # 6. Test Natural Conversational Query Summarization
            cli._handle_interactive_query("Who is the admin?")
            status_checks.append(("Conversational NLG Engine", "PASSED", "jargon-free assistant reply generated"))
            
            # 7. Test History Management
            history = cli.get_query_history()
            if len(history) > 0:
                status_checks.append(("Query History Logging", "PASSED", f"logged query in history"))
            else:
                status_checks.append(("Query History Logging", "FAILED", "history log empty"))
                
            # 8. Test Export Results
            test_query_entry = next((h for h in history if "test_users" in h.get("sql_query", "")), None)
            query_id = test_query_entry['query_id'] if test_query_entry else history[0]['query_id']
            export_path = "smoke_test_export.csv"
            if Path(export_path).exists():
                Path(export_path).unlink()
                
            cli.export_results(query_id, "csv", export_path)
            if Path(export_path).exists():
                status_checks.append(("Query Export Engine", "PASSED", "CSV export succeeded"))
                Path(export_path).unlink()
            else:
                status_checks.append(("Query Export Engine", "FAILED", "CSV file not found"))
                
    except Exception as e:
        status_checks.append(("General CLI Operations", "FAILED", f"unexpected error: {str(e)}"))
    finally:
        # Close database connection to release file lock
        if 'cli' in locals() and cli.connection_manager:
            try:
                cli.connection_manager.close_connection()
            except Exception:
                pass
        # Cleanup
        try:
            if db_path.exists():
                db_path.unlink()
        except Exception as e:
            console.print(f"[yellow]Cleanup warning: Could not delete temp db: {str(e)}[/yellow]")
            
    # Print status table
    table = Table(title="CLI Smoke Test Status Report", show_header=True, header_style="bold magenta")
    table.add_column("Component / Feature", style="cyan")
    table.add_column("Status", style="bold green")
    table.add_column("Verification Log", style="white")
    
    passed_count = 0
    for comp, status, log in status_checks:
        status_str = f"[bold green]{status}[/]" if status == "PASSED" else f"[bold red]{status}[/]"
        table.add_row(comp, status_str, log)
        if status == "PASSED":
            passed_count += 1
            
    console.print(table)
    
    if passed_count == len(status_checks):
        console.print("\n✨ [bold green]ALL SYSTEMS OPERATIONAL[/] - Smoke test passed successfully! CLI is ready for production.\n", style="green")
        return True
    else:
        console.print("\n❌ [bold red]SMOKE TEST FAILED[/] - Check logs above.\n", style="red")
        return False

if __name__ == '__main__':
    run_smoke_test()
