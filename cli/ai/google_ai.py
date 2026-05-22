"""
Google AI Service for database operations
Integrates with Google Vertex AI for natural language processing
"""

import os
import json
from typing import Dict, List, Any, Optional

try:
    import google.generativeai as genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

try:
    from google.cloud import aiplatform
    HAS_VERTEX = True
except ImportError:
    HAS_VERTEX = False

class GoogleAIService:
    """Service for interacting with Google AI / Gemini Platform"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = config.get('GEMINI_API_KEY')
        self.model_name = config.get('VERTEX_AI_MODEL', 'gemini-1.5-flash')
        
        self.use_genai = False
        self.use_vertex = False
        self.model = None
        
        # Check for standard Developer Gemini API Key
        if self.api_key and HAS_GENAI:
            # If default model is legacy bison, convert to modern Gemini
            model_to_use = self.model_name
            if 'bison' in model_to_use:
                model_to_use = 'gemini-1.5-flash'
            
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(model_to_use)
            self.use_genai = True
        
        # Fallback to Vertex AI
        elif HAS_VERTEX:
            self.project_id = config.get('GOOGLE_CLOUD_PROJECT_ID')
            self.location = config.get('VERTEX_AI_LOCATION', 'us-central1')
            
            if self.project_id:
                aiplatform.init(project=self.project_id, location=self.location)
                
                # Check model naming to use correct sub-class
                if 'bison' in self.model_name:
                    # Legacy PaLM
                    self.model = aiplatform.TextGenerationModel.from_pretrained(self.model_name)
                    self.use_vertex = True
                else:
                    # Modern Vertex Gemini
                    import vertexai
                    from vertexai.generative_models import GenerativeModel
                    vertexai.init(project=self.project_id, location=self.location)
                    self.model = GenerativeModel(self.model_name)
                    self.use_vertex = True
        
        # Raise error if no model initialized
        if not self.model:
            raise ValueError(
                "AI service initialization failed. Please set GEMINI_API_KEY in your environment, "
                "or configure GOOGLE_CLOUD_PROJECT_ID and GCP credentials."
            )
        
        # Database schema cache
        self.database_schema = {}
        
    def set_database_schema(self, schema: Dict[str, List[Dict]]) -> None:
        """Set the database schema for AI context"""
        self.database_schema = schema
        
    def _call_model(self, prompt: str) -> str:
        """Call the active AI model and return the raw string text response"""
        if not self.model:
            raise RuntimeError("AI model not initialized.")
            
        if self.use_genai:
            response = self.model.generate_content(prompt)
            return response.text
        elif self.use_vertex:
            if hasattr(self.model, 'generate_content'):
                response = self.model.generate_content(prompt)
                return response.text
            else:
                response = self.model.predict(prompt)
                return response.text
        else:
            raise RuntimeError("No active AI model connection.")
    
    def generate_sql(self, natural_query: str, schema: Dict[str, List[Dict]]) -> str:
        """Generate SQL from natural language query"""
        
        # Create prompt for SQL generation
        prompt = self._create_sql_generation_prompt(natural_query, schema)
        
        # Generate response using AI
        response_text = self._call_model(prompt)
        
        # Extract SQL from response
        sql_query = self._extract_sql_from_response(response_text)
        
        return sql_query
    
    def analyze_query(self, sql_query: str, schema: Dict[str, List[Dict]], 
                     explain: bool = True, optimize: bool = True) -> Dict:
        """Analyze SQL query and provide insights"""
        
        # Create analysis prompt
        prompt = self._create_analysis_prompt(sql_query, schema, explain, optimize)
        
        # Generate response using AI
        response_text = self._call_model(prompt)
        
        # Parse analysis response
        analysis = self._parse_analysis_response(response_text)
        
        return analysis
    
    def get_query_suggestions(self, intent: str, schema: Dict[str, List[Dict]]) -> List[Dict]:
        """Get query suggestions based on intent"""
        
        # Create suggestions prompt
        prompt = self._create_suggestions_prompt(intent, schema)
        
        # Generate response using AI
        response_text = self._call_model(prompt)
        
        # Parse suggestions response
        suggestions = self._parse_suggestions_response(response_text)
        
        return suggestions
    
    def _create_sql_generation_prompt(self, natural_query: str, schema: Dict[str, List[Dict]]) -> str:
        """Create prompt for SQL generation"""
        
        schema_text = self._format_schema_for_prompt(schema)
        
        prompt = f"""
You are an expert SQL developer. Convert the following natural language query to SQL.

Database Schema:
{schema_text}

Natural Language Query: {natural_query}

Instructions:
1. Generate only the SQL query, no explanations
2. Use proper SQL syntax for the database type
3. Include appropriate JOINs if multiple tables are needed
4. Use meaningful table aliases
5. Add LIMIT clause if not specified in the query
6. Ensure the query is safe and follows best practices

SQL Query:
"""
        return prompt
    
    def _create_analysis_prompt(self, sql_query: str, schema: Dict[str, List[Dict]], 
                               explain: bool, optimize: bool) -> str:
        """Create prompt for query analysis"""
        
        schema_text = self._format_schema_for_prompt(schema)
        
        analysis_requests = []
        if explain:
            analysis_requests.append("explain what the query does")
        if optimize:
            analysis_requests.append("suggest optimizations")
        
        analysis_text = " and ".join(analysis_requests)
        
        prompt = f"""
You are a database performance expert. Analyze the following SQL query and {analysis_text}.

Database Schema:
{schema_text}

SQL Query: {sql_query}

Please provide a JSON response with the following structure:
{{
    "explanation": "What the query does",
    "optimization_suggestions": ["suggestion1", "suggestion2"],
    "performance_analysis": "Performance insights",
    "security_notes": ["security note 1", "security note 2"]
}}

Response:
"""
        return prompt
    
    def _create_suggestions_prompt(self, intent: str, schema: Dict[str, List[Dict]]) -> str:
        """Create prompt for query suggestions"""
        
        schema_text = self._format_schema_for_prompt(schema)
        
        prompt = f"""
You are a database expert. Based on the user's intent, suggest relevant SQL queries.

Database Schema:
{schema_text}

User Intent: {intent}

Please provide 3-5 query suggestions in JSON format:
{{
    "suggestions": [
        {{
            "query": "SQL query",
            "description": "What this query does",
            "complexity": "Easy/Medium/Hard"
        }}
    ]
}}

Response:
"""
        return prompt
    
    def _format_schema_for_prompt(self, schema: Dict[str, List[Dict]]) -> str:
        """Format database schema for AI prompt"""
        
        schema_text = ""
        for table_name, columns in schema.items():
            schema_text += f"\nTable: {table_name}\n"
            for column in columns:
                schema_text += f"  - {column['name']} ({column['type']})"
                if column.get('description'):
                    schema_text += f" - {column['description']}"
                schema_text += "\n"
        
        return schema_text
    
    def _extract_sql_from_response(self, response: str) -> str:
        """Extract SQL query from AI response"""
        
        # Clean up the response
        response = response.strip()
        
        # Remove markdown code blocks if present
        if response.startswith('```sql'):
            response = response[7:]
        if response.startswith('```'):
            response = response[3:]
        if response.endswith('```'):
            response = response[:-3]
        
        # Remove any explanatory text before the SQL
        lines = response.split('\n')
        sql_lines = []
        in_sql = False
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this line looks like SQL
            if any(keyword in line.upper() for keyword in ['SELECT', 'FROM', 'WHERE', 'JOIN', 'GROUP', 'ORDER', 'LIMIT']):
                in_sql = True
            
            if in_sql:
                sql_lines.append(line)
        
        return ' '.join(sql_lines)
    
    def _parse_analysis_response(self, response: str) -> Dict:
        """Parse analysis response from AI"""
        
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = response[start_idx:end_idx]
                analysis = json.loads(json_str)
            else:
                # Fallback: create basic analysis structure
                analysis = {
                    'explanation': response,
                    'optimization_suggestions': [],
                    'performance_analysis': '',
                    'security_notes': []
                }
        except json.JSONDecodeError:
            # Fallback: create basic analysis structure
            analysis = {
                'explanation': response,
                'optimization_suggestions': [],
                'performance_analysis': '',
                'security_notes': []
            }
        
        return analysis
    
    def _parse_suggestions_response(self, response: str) -> List[Dict]:
        """Parse suggestions response from AI"""
        
        try:
            # Try to extract JSON from response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)
                return data.get('suggestions', [])
            else:
                return []
        except json.JSONDecodeError:
            return []
    
    def generate_conversational_response(self, user_query: str, results: List[Dict]) -> str:
        """Generate a natural language conversational response based on query results"""
        
        # Limit results size to prevent token overflow
        results_subset = results[:50]
        results_json = json.dumps(results_subset, indent=2, default=str)
        
        prompt = f"""
You are a friendly, intelligent, and highly professional database assistant.
The user asked: "{user_query}"

To answer their question, we queried the database and obtained the following raw data results:
{results_json}

Please formulate a clear, helpful, and completely non-technical natural language response answering their question based on these results.

Crucial Instructions:
1. Do NOT mention SQL, NoSQL, databases, tables, columns, schemas, keys, or any technical terms (like 'SELECT', 'PostgreSQL', 'MySQL', 'database query', etc.).
2. Speak as if you naturally know this information. Address the user directly in standard, warm, conversational language.
3. If there are lists of items or numbers, present them in a beautifully structured, reader-friendly format (like bullet points or a friendly summary paragraph).
4. Keep the tone warm, concise, and professional.

Response:
"""
        return self._call_model(prompt)

    def generate_conversational_error_response(self, user_query: str, error_message: str) -> str:
        """Generate a friendly error message in natural language"""
        prompt = f"""
The user asked: "{user_query}"

We encountered an issue trying to retrieve this information. The technical error was: "{error_message}"

Please write a warm, friendly, and non-technical natural language response explaining that we couldn't retrieve the information at the moment.
Do NOT mention SQL, databases, tables, code, or any database engines/languages (PostgreSQL, MySQL, NoSQL, etc.). Keep it very polite and human-friendly.

Response:
"""
        return self._call_model(prompt)

    def validate_credentials(self) -> bool:
        """Validate Google Cloud credentials"""
        try:
            # Test connection to AI model
            test_prompt = "Hello"
            self._call_model(test_prompt)
            return True
        except Exception as e:
            print(f"Credential validation failed: {str(e)}")
            return False 