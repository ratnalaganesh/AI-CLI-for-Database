"""
History Manager
Handles query history storage and retrieval
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

class HistoryManager:
    """Manages query history storage and retrieval"""
    
    def __init__(self, history_file: str = '.query_history.json'):
        self.history_file = history_file
        self.max_history_size = 1000  # Maximum number of history entries
        
    def add_query(self, query_id: str, sql_query: str, results_count: int, 
                  execution_time: float, timestamp: datetime) -> None:
        """Add a query to history"""
        
        history_entry = {
            'query_id': query_id,
            'sql_query': sql_query,
            'results_count': results_count,
            'execution_time': execution_time,
            'timestamp': timestamp.isoformat(),
            'success': True
        }
        
        # Load existing history
        history = self._load_history()
        
        # Add new entry
        history.append(history_entry)
        
        # Limit history size
        if len(history) > self.max_history_size:
            history = history[-self.max_history_size:]
        
        # Save history
        self._save_history(history)
    
    def add_failed_query(self, query_id: str, sql_query: str, error: str, 
                        timestamp: datetime) -> None:
        """Add a failed query to history"""
        
        history_entry = {
            'query_id': query_id,
            'sql_query': sql_query,
            'error': error,
            'timestamp': timestamp.isoformat(),
            'success': False
        }
        
        # Load existing history
        history = self._load_history()
        
        # Add new entry
        history.append(history_entry)
        
        # Limit history size
        if len(history) > self.max_history_size:
            history = history[-self.max_history_size:]
        
        # Save history
        self._save_history(history)
    
    def get_recent_queries(self, limit: int = 10) -> List[Dict]:
        """Get recent queries from history"""
        
        history = self._load_history()
        
        # Return most recent queries
        return history[-limit:] if history else []
    
    def get_query(self, query_id: str) -> Optional[Dict]:
        """Get a specific query by ID"""
        
        history = self._load_history()
        
        for entry in history:
            if entry['query_id'] == query_id:
                return entry
        
        return None
    
    def search_history(self, search_term: str, limit: int = 10) -> List[Dict]:
        """Search history for queries containing the search term"""
        
        history = self._load_history()
        results = []
        
        search_term_lower = search_term.lower()
        
        for entry in reversed(history):  # Search from most recent
            if (search_term_lower in entry['sql_query'].lower() or 
                search_term_lower in entry.get('error', '').lower()):
                results.append(entry)
                
                if len(results) >= limit:
                    break
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get history statistics"""
        
        history = self._load_history()
        
        if not history:
            return {
                'total_queries': 0,
                'successful_queries': 0,
                'failed_queries': 0,
                'average_execution_time': 0,
                'most_common_tables': [],
                'total_execution_time': 0
            }
        
        successful_queries = [q for q in history if q.get('success', True)]
        failed_queries = [q for q in history if not q.get('success', True)]
        
        # Calculate average execution time
        execution_times = [q['execution_time'] for q in successful_queries if 'execution_time' in q]
        avg_execution_time = sum(execution_times) / len(execution_times) if execution_times else 0
        
        # Analyze table usage
        table_usage = {}
        for query in history:
            sql = query['sql_query'].upper()
            # Simple table detection (can be improved)
            if 'FROM' in sql:
                parts = sql.split('FROM')
                for part in parts[1:]:
                    if 'WHERE' in part:
                        table_part = part.split('WHERE')[0]
                    elif 'JOIN' in part:
                        table_part = part.split('JOIN')[0]
                    else:
                        table_part = part
                    
                    # Extract table names (simplified)
                    words = table_part.strip().split()
                    for word in words:
                        if word and not word.startswith(('(', ')', ',', ';')):
                            table_usage[word] = table_usage.get(word, 0) + 1
        
        most_common_tables = sorted(table_usage.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_queries': len(history),
            'successful_queries': len(successful_queries),
            'failed_queries': len(failed_queries),
            'average_execution_time': avg_execution_time,
            'most_common_tables': most_common_tables,
            'total_execution_time': sum(execution_times)
        }
    
    def clear_history(self) -> None:
        """Clear all history"""
        
        if os.path.exists(self.history_file):
            os.remove(self.history_file)
    
    def export_history(self, output_file: str, format: str = 'json') -> None:
        """Export history to file"""
        
        history = self._load_history()
        
        if format.lower() == 'json':
            with open(output_file, 'w') as f:
                json.dump(history, f, indent=2)
        
        elif format.lower() == 'csv':
            import csv
            
            with open(output_file, 'w', newline='') as f:
                if history:
                    fieldnames = history[0].keys()
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(history)
        
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def import_history(self, input_file: str, format: str = 'json') -> None:
        """Import history from file"""
        
        if format.lower() == 'json':
            with open(input_file, 'r') as f:
                imported_history = json.load(f)
        
        elif format.lower() == 'csv':
            import csv
            
            imported_history = []
            with open(input_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    imported_history.append(row)
        
        else:
            raise ValueError(f"Unsupported import format: {format}")
        
        # Load existing history
        existing_history = self._load_history()
        
        # Merge histories
        merged_history = existing_history + imported_history
        
        # Remove duplicates based on query_id
        seen_ids = set()
        unique_history = []
        for entry in merged_history:
            if entry['query_id'] not in seen_ids:
                seen_ids.add(entry['query_id'])
                unique_history.append(entry)
        
        # Limit history size
        if len(unique_history) > self.max_history_size:
            unique_history = unique_history[-self.max_history_size:]
        
        # Save merged history
        self._save_history(unique_history)
    
    def _load_history(self) -> List[Dict]:
        """Load history from file"""
        
        if not os.path.exists(self.history_file):
            return []
        
        try:
            with open(self.history_file, 'r') as f:
                history = json.load(f)
                return history if isinstance(history, list) else []
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def _save_history(self, history: List[Dict]) -> None:
        """Save history to file"""
        
        # Create directory if it doesn't exist
        history_path = Path(self.history_file)
        history_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.history_file, 'w') as f:
            json.dump(history, f, indent=2)
    
    def get_history_file_path(self) -> str:
        """Get the full path to the history file"""
        return os.path.abspath(self.history_file) 