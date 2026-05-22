"""
Core Database CLI functionality
Handles AI integration, database operations, and interactive mode
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich.syntax import Syntax
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.styles import Style

from .ai.google_ai import GoogleAIService
from .database.connection_manager import DatabaseConnectionManager
from .database.query_executor import QueryExecutor
from .utils.history_manager import HistoryManager
from .utils.export_manager import ExportManager
from .utils.query_validator import QueryValidator

console = Console()

class DatabaseCLI:
    """Main CLI class for AI-powered database operations"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.ai_service = GoogleAIService(config)
        self.connection_manager = DatabaseConnectionManager(config)
        self.query_executor = QueryExecutor()
        self.history_manager = HistoryManager(config.get('HISTORY_FILE', '.query_history.json'))
        self.export_manager = ExportManager()
        self.query_validator = QueryValidator()
        
        # Interactive mode state
        self.session = None
        self.is_connected = False
        
        # Try to auto-connect if default db configured
        db_type = config.get('DEFAULT_DB_TYPE')
        database = config.get('DEFAULT_DB_NAME')
        if db_type and database:
            try:
                self.connect(
                    db_type=db_type,
                    host=config.get('DEFAULT_DB_HOST'),
                    port=config.get('DEFAULT_DB_PORT'),
                    database=database,
                    user=config.get('DEFAULT_DB_USER'),
                    password=config.get('DEFAULT_DB_PASSWORD')
                )
            except Exception:
                # Silent fallback so the CLI still starts even if DB is offline
                pass
        
    def connect(self, db_type: str, host: str = None, port: int = None, 
                database: str = None, user: str = None, password: str = None, 
                ssl: bool = False) -> None:
        """Connect to a database"""
        
        # Use config defaults if not provided
        db_type = db_type or self.config.get('DEFAULT_DB_TYPE', 'postgresql')
        host = host or self.config.get('DEFAULT_DB_HOST', 'localhost')
        port = port or self.config.get('DEFAULT_DB_PORT', 5432)
        database = database or self.config.get('DEFAULT_DB_NAME')
        user = user or self.config.get('DEFAULT_DB_USER')
        password = password or self.config.get('DEFAULT_DB_PASSWORD')
        
        if db_type.lower() == 'sqlite':
            if not database:
                raise ValueError("Database name/path is required for SQLite")
        else:
            if not all([database, user, password]):
                raise ValueError("Database name, user, and password are required for " + db_type)
        
        # Connect to database
        self.connection_manager.connect(
            db_type=db_type,
            host=host,
            port=port,
            database=database,
            user=user,
            password=password,
            ssl=ssl
        )
        
        self.is_connected = True
        console.print(f"✅ Connected to {db_type} database: {database}", style="green")
        
        # Get database schema for AI context
        schema = self.connection_manager.get_schema()
        self.ai_service.set_database_schema(schema)
        
    def generate_sql_from_natural_language(self, natural_query: str) -> str:
        """Generate SQL from natural language using Google AI"""
        
        if not self.is_connected:
            raise ConnectionError("Not connected to any database")
        
        # Get database schema for context
        schema = self.connection_manager.get_schema()
        
        # Generate SQL using AI
        sql_query = self.ai_service.generate_sql(natural_query, schema)
        
        # Validate the generated SQL
        if self.config.get('ENABLE_QUERY_VALIDATION', True):
            self.query_validator.validate_sql(sql_query)
        
        return sql_query
    
    def execute_query(self, sql_query: str, limit: int = 100) -> Tuple[List[Dict], Dict]:
        """Execute a SQL query and return results"""
        
        if not self.is_connected:
            raise ConnectionError("Not connected to any database")
        
        # Execute query
        results, metadata = self.query_executor.execute(
            self.connection_manager.get_connection(),
            sql_query,
            limit
        )
        
        # Store in history
        query_id = str(uuid.uuid4())
        self.history_manager.add_query(
            query_id=query_id,
            sql_query=sql_query,
            results_count=len(results),
            execution_time=metadata.get('execution_time', 0),
            timestamp=datetime.now()
        )
        
        return results, metadata
    
    def display_results(self, results: List[Dict], format: str = 'table') -> None:
        """Display query results in the specified format"""
        
        if not results:
            console.print("No results found", style="yellow")
            return
        
        if format == 'table':
            self._display_table(results)
        elif format == 'json':
            console.print(json.dumps(results, indent=2, default=str))
        elif format == 'csv':
            df = pd.DataFrame(results)
            console.print(df.to_csv(index=False))
    
    def _display_table(self, results: List[Dict]) -> None:
        """Display results in a rich table format"""
        
        if not results:
            return
        
        # Create table
        table = Table(title="Query Results", show_header=True, header_style="bold magenta")
        
        # Add columns
        for column in results[0].keys():
            table.add_column(column, style="cyan")
        
        # Add rows
        for row in results:
            table.add_row(*[str(value) for value in row.values()])
        
        console.print(table)
        console.print(f"📊 Total rows: {len(results)}", style="green")
    
    def analyze_query(self, sql_query: str, explain: bool = True, optimize: bool = True) -> Dict:
        """Analyze a SQL query using AI"""
        
        if not self.is_connected:
            raise ConnectionError("Not connected to any database")
        
        # Get database schema for context
        schema = self.connection_manager.get_schema()
        
        # Analyze query using AI
        analysis = self.ai_service.analyze_query(sql_query, schema, explain, optimize)
        
        return analysis
    
    def display_analysis(self, analysis: Dict) -> None:
        """Display query analysis results"""
        
        # Create analysis panel
        analysis_text = Text()
        
        if analysis.get('explanation'):
            analysis_text.append("📝 Query Explanation:\n", style="bold blue")
            analysis_text.append(analysis['explanation'] + "\n\n", style="white")
        
        if analysis.get('optimization_suggestions'):
            analysis_text.append("💡 Optimization Suggestions:\n", style="bold green")
            for suggestion in analysis['optimization_suggestions']:
                analysis_text.append(f"• {suggestion}\n", style="yellow")
            analysis_text.append("\n")
        
        if analysis.get('performance_analysis'):
            analysis_text.append("⚡ Performance Analysis:\n", style="bold red")
            analysis_text.append(analysis['performance_analysis'] + "\n\n", style="white")
        
        if analysis.get('security_notes'):
            analysis_text.append("🔒 Security Notes:\n", style="bold orange")
            for note in analysis['security_notes']:
                analysis_text.append(f"• {note}\n", style="yellow")
        
        panel = Panel(analysis_text, title="Query Analysis", border_style="blue")
        console.print(panel)
    
    def get_query_suggestions(self, intent: str, tables: str = None) -> List[Dict]:
        """Get AI-powered query suggestions"""
        
        if not self.is_connected:
            raise ConnectionError("Not connected to any database")
        
        # Get database schema for context
        schema = self.connection_manager.get_schema()
        
        # Filter schema by specified tables
        if tables:
            table_list = [t.strip() for t in tables.split(',')]
            schema = {k: v for k, v in schema.items() if k in table_list}
        
        # Get suggestions using AI
        suggestions = self.ai_service.get_query_suggestions(intent, schema)
        
        return suggestions
    
    def display_suggestions(self, suggestions: List[Dict]) -> None:
        """Display query suggestions"""
        
        if not suggestions:
            console.print("No suggestions found", style="yellow")
            return
        
        # Create suggestions table
        table = Table(title="Query Suggestions", show_header=True, header_style="bold magenta")
        table.add_column("Suggestion", style="cyan")
        table.add_column("Description", style="green")
        table.add_column("Complexity", style="yellow")
        
        for suggestion in suggestions:
            table.add_row(
                suggestion.get('query', ''),
                suggestion.get('description', ''),
                suggestion.get('complexity', 'Medium')
            )
        
        console.print(table)
    
    def get_query_history(self, limit: int = 10) -> List[Dict]:
        """Get query history"""
        return self.history_manager.get_recent_queries(limit)
    
    def display_history(self, history: List[Dict]) -> None:
        """Display query history"""
        
        if not history:
            console.print("No query history found", style="yellow")
            return
        
        # Create history table
        table = Table(title="Query History", show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("Query", style="green")
        table.add_column("Results", style="yellow")
        table.add_column("Time", style="blue")
        table.add_column("Date", style="white")
        
        for entry in history:
            query_preview = entry['sql_query'][:50] + "..." if len(entry['sql_query']) > 50 else entry['sql_query']
            table.add_row(
                entry['query_id'][:8],
                query_preview,
                str(entry['results_count']),
                f"{entry['execution_time']:.2f}s",
                entry['timestamp'].strftime("%Y-%m-%d %H:%M")
            )
        
        console.print(table)
    
    def clear_history(self) -> None:
        """Clear query history"""
        self.history_manager.clear_history()
    
    def export_results(self, query_id: str, format: str, output_path: str) -> None:
        """Export query results"""
        
        # Get query from history
        query_entry = self.history_manager.get_query(query_id)
        if not query_entry:
            raise ValueError(f"Query with ID {query_id} not found in history")
        
        # Re-execute query to get fresh results
        results, _ = self.execute_query(query_entry['sql_query'])
        
        # Export results
        self.export_manager.export(results, format, output_path)
    
    def start_interactive_mode(self) -> None:
        """Start interactive mode"""
        
        if not self.is_connected:
            # Try to connect using config defaults if available
            db_type = self.config.get('DEFAULT_DB_TYPE')
            database = self.config.get('DEFAULT_DB_NAME')
            if db_type and database:
                try:
                    self.connect(
                        db_type=db_type,
                        host=self.config.get('DEFAULT_DB_HOST'),
                        port=self.config.get('DEFAULT_DB_PORT'),
                        database=database,
                        user=self.config.get('DEFAULT_DB_USER'),
                        password=self.config.get('DEFAULT_DB_PASSWORD')
                    )
                except Exception as e:
                    console.print(f"⚠️  Could not automatically connect using config: {str(e)}", style="yellow")
        
        if not self.is_connected:
            console.print("⚠️  Not connected to any database. Please connect first.", style="yellow")
            return
        
        # Setup prompt session
        self.session = PromptSession()
        
        # Setup command and schema completer dynamically
        autocomplete_words = [
            'help', 'query', 'analyze', 'suggest', 'history', 'export', 
            'clear', 'schema', 'tables', 'exit', 'quit'
        ]
        try:
            schema = self.connection_manager.get_schema()
            for table_name, columns in schema.items():
                autocomplete_words.append(table_name)
                for col in columns:
                    autocomplete_words.append(col['name'])
        except Exception:
            pass
            
        completer = WordCompleter(list(set(autocomplete_words)), ignore_case=True)
        
        # Setup prompt style
        style = Style.from_dict({
            'prompt': 'ansicyan bold',
        })
        
        console.print(Panel(
            "🤖 AI-Powered Database CLI - Interactive Mode\n"
            "Type 'help' for available commands\n"
            "Type 'exit' or 'quit' to exit",
            title="Interactive Mode",
            border_style="blue"
        ))
        
        while True:
            try:
                # Get user input
                user_input = self.session.prompt(
                    "db-cli> ",
                    completer=completer,
                    style=style
                ).strip()
                
                if not user_input:
                    continue
                
                # Parse command
                parts = user_input.split(' ', 1)
                command = parts[0].lower()
                args = parts[1] if len(parts) > 1 else ""
                
                # Handle commands
                # Handle interactive commands
                interactive_commands = ['help', 'query', 'analyze', 'suggest', 'history', 'export', 'clear', 'schema', 'tables', 'exit', 'quit']
                
                if command in interactive_commands:
                    if command in ['exit', 'quit']:
                        console.print("👋 Goodbye!", style="blue")
                        break
                    elif command == 'help':
                        self._show_interactive_help()
                    elif command == 'query':
                        self._handle_interactive_query(args)
                    elif command == 'analyze':
                        self._handle_interactive_analyze(args)
                    elif command == 'suggest':
                        self._handle_interactive_suggest(args)
                    elif command == 'history':
                        self._handle_interactive_history(args)
                    elif command == 'export':
                        self._handle_interactive_export(args)
                    elif command == 'clear':
                        self.clear_history()
                        console.print("✅ History cleared!", style="green")
                    elif command == 'schema':
                        self._show_schema()
                    elif command == 'tables':
                        self._show_tables()
                else:
                    # Unrecognized command: treat as a direct query (SQL or Natural Language)
                    self._handle_interactive_query(user_input)
                    
            except KeyboardInterrupt:
                console.print("\n👋 Goodbye!", style="blue")
                break
            except Exception as e:
                console.print(f"❌ Error: {str(e)}", style="red")
    
    def _show_interactive_help(self) -> None:
        """Show interactive mode help"""
        help_text = Text()
        help_text.append("Available Commands:\n\n", style="bold blue")
        help_text.append("query <sql_or_natural>  - Execute SQL or natural language query\n", style="green")
        help_text.append("analyze <sql>           - Analyze and optimize SQL query\n", style="green")
        help_text.append("suggest <intent>        - Get query suggestions\n", style="green")
        help_text.append("history                 - Show query history\n", style="green")
        help_text.append("export <id> <format>    - Export query results\n", style="green")
        help_text.append("clear                   - Clear query history\n", style="green")
        help_text.append("schema                  - Show database schema\n", style="green")
        help_text.append("tables                  - Show available tables\n", style="green")
        help_text.append("help                    - Show this help\n", style="green")
        help_text.append("exit/quit               - Exit interactive mode\n", style="green")
        
        panel = Panel(help_text, title="Interactive Help", border_style="green")
        console.print(panel)
    
    def _handle_interactive_query(self, args: str) -> None:
        """Handle interactive query command"""
        if not args:
            args = Prompt.ask("Enter your query")
        
        is_natural = not args.strip().upper().startswith('SELECT')
        
        try:
            if is_natural:
                # Converse in pure natural language:
                # 1. Generate SQL silently
                sql_query = self.generate_sql_from_natural_language(args)
                
                # 2. Execute SQL silently
                results, metadata = self.execute_query(sql_query)
                
                # 3. Generate conversational response based on results
                response = self.ai_service.generate_conversational_response(args, results)
                
                # 4. Display conversational response beautifully
                panel = Panel(response, title="Assistant Response", border_style="green", padding=(1, 2))
                console.print(panel)
            else:
                # Execute raw SQL technically
                results, metadata = self.execute_query(args)
                self.display_results(results)
                
        except Exception as e:
            if is_natural:
                try:
                    # Provide natural language error message
                    err_response = self.ai_service.generate_conversational_error_response(args, str(e))
                    panel = Panel(err_response, title="Assistant Response", border_style="red", padding=(1, 2))
                    console.print(panel)
                except Exception:
                    console.print(f"❌ Error: {str(e)}", style="red")
            else:
                console.print(f"❌ Query failed: {str(e)}", style="red")
    
    def _handle_interactive_analyze(self, args: str) -> None:
        """Handle interactive analyze command"""
        if not args:
            args = Prompt.ask("Enter SQL query to analyze")
        
        try:
            analysis = self.analyze_query(args)
            self.display_analysis(analysis)
        except Exception as e:
            console.print(f"❌ Analysis failed: {str(e)}", style="red")
    
    def _handle_interactive_suggest(self, args: str) -> None:
        """Handle interactive suggest command"""
        if not args:
            args = Prompt.ask("Describe what you want to query")
        
        try:
            suggestions = self.get_query_suggestions(args)
            self.display_suggestions(suggestions)
        except Exception as e:
            console.print(f"❌ Suggestion generation failed: {str(e)}", style="red")
    
    def _handle_interactive_history(self, args: str) -> None:
        """Handle interactive history command"""
        try:
            limit = int(args) if args else 10
            history = self.get_query_history(limit)
            self.display_history(history)
        except ValueError:
            console.print("❌ Invalid limit. Please provide a number.", style="red")
        except Exception as e:
            console.print(f"❌ History operation failed: {str(e)}", style="red")
    
    def _handle_interactive_export(self, args: str) -> None:
        """Handle interactive export command"""
        try:
            parts = args.split()
            if len(parts) < 2:
                query_id = Prompt.ask("Enter query ID")
                format = Prompt.ask("Enter export format", choices=["csv", "json", "excel"])
            else:
                query_id, format = parts[0], parts[1]
            
            output_path = f"query_results_{query_id}.{format}"
            self.export_results(query_id, format, output_path)
            console.print(f"✅ Results exported to {output_path}", style="green")
            
        except Exception as e:
            console.print(f"❌ Export failed: {str(e)}", style="red")
    
    def _show_schema(self) -> None:
        """Show database schema"""
        try:
            schema = self.connection_manager.get_schema()
            
            schema_text = Text()
            for table_name, columns in schema.items():
                schema_text.append(f"\n📋 Table: {table_name}\n", style="bold blue")
                for column in columns:
                    schema_text.append(f"  • {column['name']} ({column['type']})\n", style="green")
            
            panel = Panel(schema_text, title="Database Schema", border_style="blue")
            console.print(panel)
            
        except Exception as e:
            console.print(f"❌ Failed to get schema: {str(e)}", style="red")
    
    def _show_tables(self) -> None:
        """Show available tables"""
        try:
            schema = self.connection_manager.get_schema()
            
            table = Table(title="Available Tables", show_header=True, header_style="bold magenta")
            table.add_column("Table Name", style="cyan")
            table.add_column("Columns", style="green")
            
            for table_name, columns in schema.items():
                table.add_row(table_name, str(len(columns)))
            
            console.print(table)
            
        except Exception as e:
            console.print(f"❌ Failed to get tables: {str(e)}", style="red") 