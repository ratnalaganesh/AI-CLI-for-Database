"""
Logging Configuration
Sets up logging for the CLI application
"""

import logging
import sys
from pathlib import Path
from typing import Optional

def setup_logging(verbose: bool = False, log_file: Optional[str] = None) -> None:
    """Setup logging configuration"""
    
    # Create logs directory if it doesn't exist
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Set log level
    log_level = logging.DEBUG if verbose else logging.INFO
    
    # Configure logging format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # Set specific logger levels
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    logging.getLogger('google.cloud').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name"""
    return logging.getLogger(name)

def log_query_execution(logger: logging.Logger, query: str, execution_time: float, 
                       rows_returned: int, error: Optional[str] = None) -> None:
    """Log query execution details"""
    
    if error:
        logger.error(f"Query failed: {error}")
        logger.error(f"Query: {query}")
    else:
        logger.info(f"Query executed successfully in {execution_time:.2f}s, returned {rows_returned} rows")
        if execution_time > 5.0:
            logger.warning(f"Slow query detected: {execution_time:.2f}s")

def log_ai_interaction(logger: logging.Logger, interaction_type: str, input_text: str, 
                      output_text: str, processing_time: float) -> None:
    """Log AI interaction details"""
    
    logger.info(f"AI {interaction_type} completed in {processing_time:.2f}s")
    logger.debug(f"AI Input: {input_text[:100]}...")
    logger.debug(f"AI Output: {output_text[:100]}...")

def log_connection_attempt(logger: logging.Logger, db_type: str, host: str, 
                          database: str, success: bool, error: Optional[str] = None) -> None:
    """Log database connection attempts"""
    
    if success:
        logger.info(f"Successfully connected to {db_type} database: {database} on {host}")
    else:
        logger.error(f"Failed to connect to {db_type} database: {database} on {host}")
        if error:
            logger.error(f"Connection error: {error}")

def log_security_event(logger: logging.Logger, event_type: str, details: str, 
                      severity: str = 'WARNING') -> None:
    """Log security-related events"""
    
    if severity.upper() == 'ERROR':
        logger.error(f"Security {event_type}: {details}")
    elif severity.upper() == 'WARNING':
        logger.warning(f"Security {event_type}: {details}")
    else:
        logger.info(f"Security {event_type}: {details}")

def log_performance_metric(logger: logging.Logger, metric_name: str, value: float, 
                          unit: str = 'seconds') -> None:
    """Log performance metrics"""
    
    logger.info(f"Performance metric - {metric_name}: {value:.2f} {unit}")
    
    # Log warnings for slow operations
    if unit == 'seconds' and value > 10.0:
        logger.warning(f"Slow operation detected: {metric_name} took {value:.2f} seconds")

def log_user_action(logger: logging.Logger, action: str, user_input: str = None) -> None:
    """Log user actions for audit purposes"""
    
    if user_input:
        # Truncate long inputs for privacy
        truncated_input = user_input[:100] + "..." if len(user_input) > 100 else user_input
        logger.info(f"User action: {action} - Input: {truncated_input}")
    else:
        logger.info(f"User action: {action}")

def log_error_with_context(logger: logging.Logger, error: Exception, context: str = None) -> None:
    """Log errors with additional context"""
    
    error_msg = f"Error in {context}: {str(error)}" if context else str(error)
    logger.error(error_msg, exc_info=True)

def log_startup_info(logger: logging.Logger, config: dict) -> None:
    """Log startup information"""
    
    logger.info("AI-Powered Database CLI starting up")
    logger.info(f"Database type: {config.get('DEFAULT_DB_TYPE', 'Not configured')}")
    logger.info(f"AI model: {config.get('VERTEX_AI_MODEL', 'Not configured')}")
    logger.info(f"Google Cloud Project: {config.get('GOOGLE_CLOUD_PROJECT_ID', 'Not configured')}")

def log_shutdown_info(logger: logging.Logger) -> None:
    """Log shutdown information"""
    
    logger.info("AI-Powered Database CLI shutting down") 