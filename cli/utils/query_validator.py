"""
Query Validator
Validates SQL queries for security and syntax issues
"""

import re
from typing import Dict, List, Any

class QueryValidator:
    """Validates SQL queries for security and syntax issues"""
    
    def __init__(self):
        # Dangerous SQL keywords that should be flagged
        self.dangerous_keywords = [
            'DROP', 'DELETE', 'UPDATE', 'INSERT', 'CREATE', 'ALTER', 'TRUNCATE',
            'EXEC', 'EXECUTE', 'EXECUTE IMMEDIATE', 'EXECUTE STATEMENT',
            'GRANT', 'REVOKE', 'DENY', 'BACKUP', 'RESTORE'
        ]
        
        # SQL injection patterns
        self.injection_patterns = [
            r"';.*--",
            r"';.*#",
            r"';.*/\*.*\*/",
            r"UNION.*SELECT",
            r"OR.*1=1",
            r"OR.*'1'='1",
            r"AND.*1=1",
            r"AND.*'1'='1",
            r"WAITFOR.*DELAY",
            r"BENCHMARK\(",
            r"SLEEP\(",
            r"pg_sleep\(",
            r"xp_cmdshell",
            r"sp_executesql"
        ]
        
        # Performance warning patterns
        self.performance_warnings = [
            r"SELECT\s+\*",
            r"SELECT.*FROM.*WHERE.*LIKE.*%",
            r"SELECT.*FROM.*WHERE.*OR",
            r"SELECT.*FROM.*WHERE.*IN\s*\(",
            r"SELECT.*FROM.*ORDER BY.*LIMIT",
            r"SELECT.*FROM.*GROUP BY.*HAVING"
        ]
    
    def validate_sql(self, sql_query: str) -> Dict[str, Any]:
        """Validate SQL query for security and syntax issues"""
        
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'suggestions': [],
            'security_score': 100,  # Start with perfect score
            'performance_score': 100
        }
        
        if not sql_query or not sql_query.strip():
            validation_result['valid'] = False
            validation_result['errors'].append("Empty query")
            return validation_result
        
        # Basic syntax validation
        self._validate_syntax(sql_query, validation_result)
        
        # Security validation
        self._validate_security(sql_query, validation_result)
        
        # Performance validation
        self._validate_performance(sql_query, validation_result)
        
        # Best practices validation
        self._validate_best_practices(sql_query, validation_result)
        
        return validation_result
    
    def _validate_syntax(self, sql_query: str, result: Dict[str, Any]) -> None:
        """Validate basic SQL syntax"""
        
        sql_upper = sql_query.upper().strip()
        
        # Check for basic SQL structure
        if not sql_upper.startswith(('SELECT', 'WITH')):
            result['warnings'].append("Query doesn't start with SELECT or WITH")
        
        # Check for balanced parentheses
        if sql_query.count('(') != sql_query.count(')'):
            result['errors'].append("Unbalanced parentheses")
            result['valid'] = False
        
        # Check for balanced quotes
        single_quotes = sql_query.count("'")
        double_quotes = sql_query.count('"')
        
        if single_quotes % 2 != 0:
            result['warnings'].append("Unbalanced single quotes")
        
        if double_quotes % 2 != 0:
            result['warnings'].append("Unbalanced double quotes")
        
        # Check for semicolon at the end
        if not sql_query.rstrip().endswith(';'):
            result['suggestions'].append("Consider adding semicolon at the end")
    
    def _validate_security(self, sql_query: str, result: Dict[str, Any]) -> None:
        """Validate query for security issues"""
        
        sql_upper = sql_query.upper()
        
        # Check for dangerous keywords
        for keyword in self.dangerous_keywords:
            if keyword in sql_upper:
                result['warnings'].append(f"Query contains potentially dangerous keyword: {keyword}")
                result['security_score'] -= 20
        
        # Check for SQL injection patterns
        for pattern in self.injection_patterns:
            if re.search(pattern, sql_upper, re.IGNORECASE):
                result['errors'].append(f"Potential SQL injection pattern detected: {pattern}")
                result['valid'] = False
                result['security_score'] -= 50
        
        # Check for dynamic SQL
        if any(keyword in sql_upper for keyword in ['EXEC', 'EXECUTE', 'sp_executesql']):
            result['warnings'].append("Dynamic SQL detected - ensure proper parameterization")
            result['security_score'] -= 30
        
        # Check for hardcoded credentials
        credential_patterns = [
            r'password\s*=\s*[\'"][^\'"]+[\'"]',
            r'pwd\s*=\s*[\'"][^\'"]+[\'"]',
            r'pass\s*=\s*[\'"][^\'"]+[\'"]'
        ]
        
        for pattern in credential_patterns:
            if re.search(pattern, sql_upper, re.IGNORECASE):
                result['errors'].append("Hardcoded credentials detected")
                result['valid'] = False
                result['security_score'] -= 40
        
        # Ensure security score doesn't go below 0
        result['security_score'] = max(0, result['security_score'])
    
    def _validate_performance(self, sql_query: str, result: Dict[str, Any]) -> None:
        """Validate query for performance issues"""
        
        sql_upper = sql_query.upper()
        
        # Check for SELECT *
        if 'SELECT *' in sql_upper:
            result['warnings'].append("Using SELECT * may impact performance - specify only needed columns")
            result['performance_score'] -= 15
        
        # Check for LIKE with leading wildcard
        if re.search(r'LIKE\s+[\'"][%_][^\'"]*[\'"]', sql_upper):
            result['warnings'].append("LIKE with leading wildcard may not use indexes efficiently")
            result['performance_score'] -= 10
        
        # Check for OR conditions
        if ' OR ' in sql_upper and 'WHERE' in sql_upper:
            result['warnings'].append("OR conditions may not use indexes efficiently - consider UNION")
            result['performance_score'] -= 10
        
        # Check for large IN clauses
        in_match = re.search(r'IN\s*\([^)]{100,}\)', sql_upper)
        if in_match:
            result['warnings'].append("Large IN clause may impact performance")
            result['performance_score'] -= 5
        
        # Check for ORDER BY without LIMIT
        if 'ORDER BY' in sql_upper and 'LIMIT' not in sql_upper:
            result['suggestions'].append("Consider adding LIMIT clause for large result sets")
            result['performance_score'] -= 5
        
        # Check for multiple JOINs
        join_count = sql_upper.count('JOIN')
        if join_count > 3:
            result['warnings'].append(f"Query has {join_count} JOINs - consider query optimization")
            result['performance_score'] -= 10
        
        # Ensure performance score doesn't go below 0
        result['performance_score'] = max(0, result['performance_score'])
    
    def _validate_best_practices(self, sql_query: str, result: Dict[str, Any]) -> None:
        """Validate query for best practices"""
        
        sql_upper = sql_query.upper()
        
        # Check for table aliases
        if 'FROM' in sql_upper and 'JOIN' in sql_upper:
            # Simple check for table aliases
            if not re.search(r'FROM\s+\w+\s+\w+', sql_upper):
                result['suggestions'].append("Consider using table aliases for better readability")
        
        # Check for proper indentation
        lines = sql_query.split('\n')
        if len(lines) > 1:
            # Check if query is properly formatted
            if not any(line.strip().startswith(('SELECT', 'FROM', 'WHERE', 'JOIN', 'GROUP', 'ORDER')) for line in lines):
                result['suggestions'].append("Consider formatting query for better readability")
        
        # Check for comments
        if '--' not in sql_query and '/*' not in sql_query:
            result['suggestions'].append("Consider adding comments for complex queries")
        
        # Check for consistent case
        if sql_query != sql_query.upper() and sql_query != sql_query.lower():
            result['suggestions'].append("Consider using consistent case for SQL keywords")
    
    def get_security_recommendations(self, sql_query: str) -> List[str]:
        """Get security recommendations for a query"""
        
        recommendations = []
        sql_upper = sql_query.upper()
        
        # Check for parameterization
        if "'" in sql_query or '"' in sql_query:
            recommendations.append("Use parameterized queries to prevent SQL injection")
        
        # Check for input validation
        if any(keyword in sql_upper for keyword in ['LIKE', 'IN', '=']):
            recommendations.append("Validate and sanitize user inputs")
        
        # Check for least privilege
        if any(keyword in sql_upper for keyword in ['SELECT', 'INSERT', 'UPDATE', 'DELETE']):
            recommendations.append("Ensure database user has minimal required privileges")
        
        # Check for logging
        recommendations.append("Log all database operations for audit purposes")
        
        return recommendations
    
    def get_performance_recommendations(self, sql_query: str) -> List[str]:
        """Get performance recommendations for a query"""
        
        recommendations = []
        sql_upper = sql_query.upper()
        
        # Check for indexes
        if 'WHERE' in sql_upper:
            recommendations.append("Ensure appropriate indexes exist for WHERE clause columns")
        
        # Check for SELECT *
        if 'SELECT *' in sql_upper:
            recommendations.append("Specify only needed columns instead of SELECT *")
        
        # Check for LIMIT
        if 'ORDER BY' in sql_upper and 'LIMIT' not in sql_upper:
            recommendations.append("Add LIMIT clause to prevent large result sets")
        
        # Check for JOIN optimization
        if 'JOIN' in sql_upper:
            recommendations.append("Ensure JOIN conditions use indexed columns")
        
        return recommendations
    
    def sanitize_query(self, sql_query: str) -> str:
        """Basic query sanitization (for display purposes only)"""
        
        # Remove comments
        sql_query = re.sub(r'--.*$', '', sql_query, flags=re.MULTILINE)
        sql_query = re.sub(r'/\*.*?\*/', '', sql_query, flags=re.DOTALL)
        
        # Remove extra whitespace
        sql_query = re.sub(r'\s+', ' ', sql_query)
        
        # Remove leading/trailing whitespace
        sql_query = sql_query.strip()
        
        return sql_query 