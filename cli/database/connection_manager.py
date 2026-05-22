"""
Database Connection Manager
Handles connections to different database types
"""

import os
import ssl
from typing import Dict, List, Any, Optional
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

class DatabaseConnectionManager:
    """Manages database connections for different database types"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.engine: Optional[Engine] = None
        self.connection = None
        self.db_type = None
        
    def connect(self, db_type: str, host: str, port: int, database: str, 
                user: str, password: str, ssl: bool = False) -> None:
        """Connect to a database"""
        
        self.db_type = db_type.lower()
        
        if self.db_type == 'postgresql':
            self._connect_postgresql(host, port, database, user, password, ssl)
        elif self.db_type == 'mysql':
            self._connect_mysql(host, port, database, user, password, ssl)
        elif self.db_type == 'sqlite':
            self._connect_sqlite(database)
        elif self.db_type == 'cloudsql':
            self._connect_cloudsql(host, port, database, user, password)
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
    
    def _connect_postgresql(self, host: str, port: int, database: str, 
                           user: str, password: str, ssl: bool) -> None:
        """Connect to PostgreSQL database"""
        
        # Build connection string
        if ssl:
            connection_string = f"postgresql://{user}:{password}@{host}:{port}/{database}?sslmode=require"
        else:
            connection_string = f"postgresql://{user}:{password}@{host}:{port}/{database}"
        
        # Create engine
        self.engine = create_engine(connection_string, echo=False)
        
        # Test connection
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except SQLAlchemyError as e:
            raise ConnectionError(f"Failed to connect to PostgreSQL: {str(e)}")
    
    def _connect_mysql(self, host: str, port: int, database: str, 
                      user: str, password: str, ssl: bool) -> None:
        """Connect to MySQL database"""
        
        # Build connection string
        if ssl:
            connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}?ssl_ca=/path/to/ca.pem"
        else:
            connection_string = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
        
        # Create engine
        self.engine = create_engine(connection_string, echo=False)
        
        # Test connection
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except SQLAlchemyError as e:
            raise ConnectionError(f"Failed to connect to MySQL: {str(e)}")
    
    def _connect_sqlite(self, database: str) -> None:
        """Connect to SQLite database"""
        
        # Create engine
        self.engine = create_engine(f"sqlite:///{database}", echo=False)
        
        # Test connection
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except SQLAlchemyError as e:
            raise ConnectionError(f"Failed to connect to SQLite: {str(e)}")
    
    def _connect_cloudsql(self, instance_name: str, port: int, database: str, 
                         user: str, password: str) -> None:
        """Connect to Google Cloud SQL"""
        
        project_id = self.config.get('GOOGLE_CLOUD_PROJECT_ID')
        region = self.config.get('CLOUD_SQL_REGION', 'us-central1')
        
        if not project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT_ID is required for Cloud SQL connections")
        
        # Initialize Cloud SQL Connector
        from google.cloud.sql.connector import Connector
        connector = Connector()
        
        # Get connection function
        def getconn():
            conn = connector.connect(
                f"{project_id}:{region}:{instance_name}",
                "pg8000",
                user=user,
                password=password,
                db=database,
            )
            return conn
        
        # Create engine
        self.engine = create_engine(
            "postgresql+pg8000://",
            creator=getconn,
            echo=False
        )
        
        # Test connection
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except SQLAlchemyError as e:
            raise ConnectionError(f"Failed to connect to Cloud SQL: {str(e)}")
    
    def get_connection(self):
        """Get the database connection"""
        if not self.engine:
            raise ConnectionError("Not connected to any database")
        return self.engine
    
    def get_schema(self) -> Dict[str, List[Dict]]:
        """Get database schema information"""
        
        if not self.engine:
            raise ConnectionError("Not connected to any database")
        
        schema = {}
        inspector = inspect(self.engine)
        
        # Get all table names
        tables = inspector.get_table_names()
        
        for table_name in tables:
            columns = []
            
            # Get column information
            for column in inspector.get_columns(table_name):
                column_info = {
                    'name': column['name'],
                    'type': str(column['type']),
                    'nullable': column.get('nullable', True),
                    'default': column.get('default'),
                    'primary_key': column.get('primary_key', False)
                }
                columns.append(column_info)
            
            # Get foreign key information
            foreign_keys = inspector.get_foreign_keys(table_name)
            for fk in foreign_keys:
                # Add foreign key info to columns
                for column_name in fk['constrained_columns']:
                    for col in columns:
                        if col['name'] == column_name:
                            col['foreign_key'] = {
                                'referenced_table': fk['referred_table'],
                                'referenced_column': fk['referred_columns'][0]
                            }
            
            schema[table_name] = columns
        
        return schema
    
    def get_table_info(self, table_name: str) -> Dict[str, Any]:
        """Get detailed information about a specific table"""
        
        if not self.engine:
            raise ConnectionError("Not connected to any database")
        
        inspector = inspect(self.engine)
        
        # Get column information
        columns = inspector.get_columns(table_name)
        
        # Get primary key
        pk = inspector.get_pk_constraint(table_name)
        
        # Get foreign keys
        foreign_keys = inspector.get_foreign_keys(table_name)
        
        # Get indexes
        indexes = inspector.get_indexes(table_name)
        
        return {
            'name': table_name,
            'columns': columns,
            'primary_key': pk,
            'foreign_keys': foreign_keys,
            'indexes': indexes
        }
    
    def test_connection(self) -> bool:
        """Test if the database connection is still valid"""
        
        if not self.engine:
            return False
        
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except SQLAlchemyError:
            return False
    
    def close_connection(self) -> None:
        """Close the database connection"""
        
        if self.engine:
            self.engine.dispose()
            self.engine = None
            self.connection = None
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get general database information"""
        
        if not self.engine:
            raise ConnectionError("Not connected to any database")
        
        info = {
            'type': self.db_type,
            'url': str(self.engine.url),
            'connected': self.test_connection()
        }
        
        if self.test_connection():
            try:
                with self.engine.connect() as conn:
                    # Get database version
                    if self.db_type == 'postgresql':
                        result = conn.execute(text("SELECT version()"))
                        info['version'] = result.fetchone()[0]
                    elif self.db_type == 'mysql':
                        result = conn.execute(text("SELECT VERSION()"))
                        info['version'] = result.fetchone()[0]
                    elif self.db_type == 'sqlite':
                        result = conn.execute(text("SELECT sqlite_version()"))
                        info['version'] = result.fetchone()[0]
                    
                    # Get database name
                    if self.db_type in ['postgresql', 'mysql']:
                        result = conn.execute(text("SELECT DATABASE()"))
                        info['database_name'] = result.fetchone()[0]
                    else:
                        info['database_name'] = str(self.engine.url)
                        
            except SQLAlchemyError as e:
                info['error'] = str(e)
        
        return info 