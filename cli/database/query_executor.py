"""
Query Executor
Handles SQL query execution with performance monitoring
"""

import time
from typing import Dict, List, Any, Tuple
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.engine import Engine

class QueryExecutor:
    """Executes SQL queries and provides performance metrics"""
    
    def __init__(self):
        self.max_execution_time = 300  # 5 minutes default timeout
        
    def execute(self, engine: Engine, sql_query: str, limit: int = 100) -> Tuple[List[Dict], Dict]:
        """Execute a SQL query and return results with metadata"""
        
        start_time = time.time()
        results = []
        metadata = {
            'execution_time': 0,
            'rows_returned': 0,
            'error': None,
            'warnings': []
        }
        
        try:
            # Add LIMIT clause if not present and query is SELECT
            if limit and sql_query.strip().upper().startswith('SELECT') and 'LIMIT' not in sql_query.upper():
                sql_query = f"{sql_query.rstrip(';')} LIMIT {limit}"
            
            # Execute query
            with engine.connect() as conn:
                # Check execution time
                if time.time() - start_time > self.max_execution_time:
                    raise TimeoutError("Query execution timeout")
                
                result = conn.execute(text(sql_query))
                
                # Fetch results
                rows = result.fetchall()
                
                # Convert to list of dictionaries
                if rows:
                    column_names = result.keys()
                    results = [dict(zip(column_names, row)) for row in rows]
                
                # Calculate execution time
                execution_time = time.time() - start_time
                metadata['execution_time'] = execution_time
                metadata['rows_returned'] = len(results)
                
                # Add warnings for large result sets
                if len(results) >= limit:
                    metadata['warnings'].append(f"Result set limited to {limit} rows")
                
                # Add warnings for slow queries
                if execution_time > 5.0:
                    metadata['warnings'].append(f"Query took {execution_time:.2f} seconds to execute")
                
        except SQLAlchemyError as e:
            metadata['error'] = str(e)
            raise e
        except TimeoutError as e:
            metadata['error'] = str(e)
            raise e
        except Exception as e:
            metadata['error'] = str(e)
            raise e
        
        return results, metadata
    
    def execute_explain(self, engine: Engine, sql_query: str) -> Dict:
        """Execute EXPLAIN on a query to get execution plan"""
        
        try:
            # Add EXPLAIN prefix
            if not sql_query.strip().upper().startswith('EXPLAIN'):
                explain_query = f"EXPLAIN {sql_query}"
            else:
                explain_query = sql_query
            
            with engine.connect() as conn:
                result = conn.execute(text(explain_query))
                rows = result.fetchall()
                
                # Convert to list of dictionaries
                if rows:
                    column_names = result.keys()
                    explain_results = [dict(zip(column_names, row)) for row in rows]
                else:
                    explain_results = []
                
                return {
                    'explain_plan': explain_results,
                    'query': sql_query
                }
                
        except SQLAlchemyError as e:
            return {
                'error': str(e),
                'query': sql_query
            }
    
    def validate_query(self, sql_query: str) -> Dict:
        """Validate SQL query syntax and structure"""
        
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'suggestions': []
        }
        
        # Basic syntax checks
        sql_upper = sql_query.strip().upper()
        
        # Check for common issues
        if not sql_upper:
            validation_result['valid'] = False
            validation_result['errors'].append("Empty query")
        
        # Check for SELECT statements
        if sql_upper.startswith('SELECT'):
            # Check for potential issues
            if 'SELECT *' in sql_upper:
                validation_result['warnings'].append("Using SELECT * may impact performance")
            
            if 'WHERE' not in sql_upper and 'JOIN' in sql_upper:
                validation_result['warnings'].append("JOIN without WHERE clause may return large result sets")
            
            if 'ORDER BY' in sql_upper and 'LIMIT' not in sql_upper:
                validation_result['suggestions'].append("Consider adding LIMIT clause for large result sets")
        
        # Check for dangerous operations
        dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'CREATE', 'ALTER', 'TRUNCATE']
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                validation_result['warnings'].append(f"Query contains {keyword} operation - ensure this is intentional")
        
        # Check for potential SQL injection patterns
        if "';" in sql_query or "';" in sql_query:
            validation_result['warnings'].append("Potential SQL injection pattern detected")
        
        return validation_result
    
    def get_query_statistics(self, engine: Engine, sql_query: str) -> Dict:
        """Get query statistics and performance metrics"""
        
        stats = {
            'estimated_rows': 0,
            'estimated_cost': 0,
            'scan_type': 'unknown',
            'index_usage': False,
            'joins': 0,
            'subqueries': 0
        }
        
        try:
            # Get execution plan
            explain_result = self.execute_explain(engine, sql_query)
            
            if 'explain_plan' in explain_result:
                plan = explain_result['explain_plan']
                
                # Analyze execution plan
                for step in plan:
                    plan_text = str(step).lower()
                    
                    # Count joins
                    if 'join' in plan_text:
                        stats['joins'] += 1
                    
                    # Check for index usage
                    if 'index' in plan_text:
                        stats['index_usage'] = True
                    
                    # Check scan type
                    if 'seq scan' in plan_text:
                        stats['scan_type'] = 'sequential'
                    elif 'index scan' in plan_text:
                        stats['scan_type'] = 'index'
                    elif 'bitmap scan' in plan_text:
                        stats['scan_type'] = 'bitmap'
                
                # Count subqueries
                sql_upper = sql_query.upper()
                stats['subqueries'] = sql_upper.count('SELECT') - 1  # Subtract main SELECT
                
        except Exception as e:
            stats['error'] = str(e)
        
        return stats
    
    def format_results(self, results: List[Dict], format_type: str = 'table') -> str:
        """Format query results in different output formats"""
        
        if not results:
            return "No results found"
        
        if format_type == 'json':
            import json
            return json.dumps(results, indent=2, default=str)
        
        elif format_type == 'csv':
            import csv
            import io
            
            output = io.StringIO()
            if results:
                writer = csv.DictWriter(output, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)
            return output.getvalue()
        
        elif format_type == 'table':
            from tabulate import tabulate
            
            if results:
                headers = results[0].keys()
                rows = [[str(value) for value in row.values()] for row in results]
                return tabulate(rows, headers=headers, tablefmt='grid')
            return "No results found"
        
        else:
            return str(results) 