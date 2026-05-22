# AI-Powered Database CLI

An intelligent command-line interface for database operations powered by Google AI services.

## Features

- 🤖 **AI-Powered Queries**: Generate SQL queries using natural language
- 🔍 **Smart Query Analysis**: Get explanations and optimizations for your queries
- 📊 **Data Visualization**: Rich table displays and data insights
- 🔐 **Secure Connections**: Google Cloud SQL integration with secure credential management
- 🎯 **Multi-Database Support**: PostgreSQL, MySQL, and SQLite support
- 💡 **Query Suggestions**: AI-powered query recommendations and improvements
- 📝 **Query History**: Track and manage your query history
- 🎨 **Beautiful UI**: Rich terminal interface with colors and formatting

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-powered-cli-for-db
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up Google Cloud credentials:
```bash
# Set your Google Cloud project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable aiplatform.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable secretmanager.googleapis.com

# Authenticate
gcloud auth application-default login
```

4. Create a `.env` file with your configuration:
```bash
cp .env.example .env
# Edit .env with your settings
```

## Usage

### Basic Commands

```bash
# Start the interactive CLI
python main.py

# Connect to a database
python main.py connect --type postgresql --host localhost --port 5432 --database mydb

# Run a natural language query
python main.py query "Show me all users who signed up in the last month"

# Analyze a query
python main.py analyze "SELECT * FROM users WHERE created_at > '2024-01-01'"

# Get query suggestions
python main.py suggest "I want to find duplicate records"
```

### Interactive Mode

```bash
python main.py
```

This starts an interactive session where you can:
- Type natural language queries (automatically translated to SQL and executed)
- Execute raw SQL queries directly without needing any command prefix
- Benefit from **dynamic, schema-aware autocomplete** that loads table and column names from your active database on the fly
- View beautifully highlighted SQL queries with `rich.syntax.Syntax` inside custom panels
- Get AI-powered suggestions
- View query history
- Export results
- Get query explanations

## Configuration

The CLI supports multiple configuration options:

### AI Engine Setup

The CLI supports two different AI engines, making setup incredibly flexible:
1. **Developer Gemini API (Recommended)**: Simply set `GEMINI_API_KEY` in your environment or `.env` file. This uses the fast, lightweight `google-generativeai` SDK and requires no GCP account setup!
2. **Enterprise Vertex AI**: If `GEMINI_API_KEY` is not set, the CLI will fall back to using Vertex AI via Google Cloud Platform. It uses modern `gemini-1.5-flash` instead of legacy PaLM models for faster, high-quality query generation and analysis.

### Database Connections
- PostgreSQL
- MySQL
- SQLite
- Google Cloud SQL

### AI Features
- Query generation from natural language
- Query optimization suggestions
- Performance analysis
- Data insights and recommendations

## Examples

### Natural Language to SQL
```
User: "Find all customers who made purchases over $100 in the last 30 days"
AI: SELECT c.*, p.amount 
     FROM customers c 
     JOIN purchases p ON c.id = p.customer_id 
     WHERE p.amount > 100 
     AND p.purchase_date >= DATE_SUB(NOW(), INTERVAL 30 DAY)
```

### Query Analysis
```
User: "Analyze this query: SELECT * FROM users"
AI: ⚠️  Warning: Using SELECT * can impact performance
    💡  Suggestion: Specify only needed columns
    📊  Estimated rows: 10,000
    ⏱️  Estimated execution time: 150ms
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details. 