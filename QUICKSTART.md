# Quick Start Guide

Get up and running with the AI-Powered Database CLI in minutes!

## Prerequisites

- Python 3.8 or higher
- Google Cloud account with Vertex AI enabled
- Database (PostgreSQL, MySQL, SQLite, or Google Cloud SQL)

## Installation

1. **Clone and install:**
```bash
git clone <repository-url>
cd ai-powered-cli-for-db
pip install -r requirements.txt
```

2. **Set up Google Cloud credentials:**
```bash
# Install Google Cloud CLI if not already installed
# https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth application-default login

# Set your project
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable aiplatform.googleapis.com
gcloud services enable sqladmin.googleapis.com
```

3. **Configure environment:**
```bash
# Copy example config
cp env.example .env

# Edit .env with your settings
nano .env
```

## Basic Usage

### 1. Connect to a Database

```bash
# PostgreSQL
python main.py connect --type postgresql --host localhost --port 5432 --database mydb --user myuser --password mypass

# MySQL
python main.py connect --type mysql --host localhost --port 3306 --database mydb --user myuser --password mypass

# SQLite
python main.py connect --type sqlite --database mydb.sqlite

# Google Cloud SQL
python main.py connect --type cloudsql --host my-instance --database mydb --user myuser --password mypass
```

### 2. Run Natural Language Queries

```bash
# Ask questions in plain English
python main.py query "Show me all users who signed up in the last month"

python main.py query "Find the top 5 most active users"

python main.py query "How many posts were created each day this week?"
```

### 3. Analyze SQL Queries

```bash
# Analyze and optimize existing SQL
python main.py analyze "SELECT * FROM users WHERE created_at > '2024-01-01'"

# Get detailed analysis
python main.py analyze "SELECT u.name, COUNT(p.id) FROM users u JOIN posts p ON u.id = p.user_id GROUP BY u.id" --explain --optimize
```

### 4. Get Query Suggestions

```bash
# Get AI-powered suggestions
python main.py suggest "I want to find users who haven't posted anything"

python main.py suggest "Show me the relationship between post length and engagement"
```

### 5. Interactive Mode

```bash
# Start interactive session
python main.py interactive

# In interactive mode, you can:
db-cli> query "Find all posts from yesterday"
db-cli> analyze "SELECT * FROM users"
db-cli> suggest "Find duplicate records"
db-cli> history
db-cli> schema
db-cli> exit
```

## Example Workflow

Here's a complete example workflow:

```bash
# 1. Connect to database
python main.py connect --type postgresql --host localhost --database myapp --user admin --password secret

# 2. Explore the database
python main.py interactive
db-cli> schema
db-cli> tables

# 3. Ask questions in natural language
db-cli> query "Show me all users who signed up this month"
db-cli> query "Find posts with more than 100 likes"
db-cli> query "Calculate the average posts per user"

# 4. Analyze existing queries
db-cli> analyze "SELECT * FROM users WHERE status = 'active'"

# 5. Get suggestions for new queries
db-cli> suggest "I want to find the most engaged users"

# 6. View history and export results
db-cli> history
db-cli> export <query_id> csv
```

## Configuration Options

### Environment Variables

```bash
# Google Cloud
GOOGLE_CLOUD_PROJECT_ID=your-project-id
VERTEX_AI_LOCATION=us-central1
VERTEX_AI_MODEL=text-bison@001

# Database defaults
DEFAULT_DB_TYPE=postgresql
DEFAULT_DB_HOST=localhost
DEFAULT_DB_PORT=5432
DEFAULT_DB_NAME=your_database
DEFAULT_DB_USER=your_username
DEFAULT_DB_PASSWORD=your_password

# CLI settings
MAX_RESULTS=1000
QUERY_TIMEOUT=30
ENABLE_QUERY_VALIDATION=true
```

### Configuration File

Create `~/.ai_db_cli/config.yaml`:

```yaml
# Google Cloud Configuration
google_cloud:
  project_id: your-project-id
  vertex_ai_location: us-central1
  vertex_ai_model: text-bison@001

# Database Configuration
database:
  default_type: postgresql
  default_host: localhost
  default_port: 5432
  default_name: your_database
  default_user: your_username
  default_password: your_password

# CLI Configuration
cli:
  max_results: 1000
  query_timeout: 30
  enable_query_validation: true
  history_file: ~/.ai_db_cli/history.json
```

## Troubleshooting

### Common Issues

1. **Google Cloud Authentication Error:**
```bash
# Re-authenticate
gcloud auth application-default login
# Verify project
gcloud config get-value project
```

2. **Database Connection Error:**
```bash
# Test connection manually
psql -h localhost -U myuser -d mydb
# Check firewall settings
# Verify credentials
```

3. **AI Service Not Working:**
```bash
# Check API enablement
gcloud services list --enabled | grep aiplatform
# Verify billing is enabled
gcloud billing accounts list
```

4. **Permission Errors:**
```bash
# Check file permissions
chmod +x main.py
# Ensure write access to history file
mkdir -p ~/.ai_db_cli
```

### Getting Help

```bash
# Show all commands
python main.py --help

# Get help for specific command
python main.py query --help
python main.py analyze --help
python main.py connect --help

# Enable verbose logging
python main.py --verbose query "Show me users"
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out [examples/](examples/) for more query examples
- Explore the interactive mode for advanced features
- Set up automated exports and scheduling
- Configure custom AI prompts for your specific use case

## Support

- Check the [troubleshooting section](#troubleshooting)
- Review the [examples](examples/) directory
- Open an issue on GitHub for bugs
- Join our community discussions 