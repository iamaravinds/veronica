"""PostgreSQL database interaction tools."""

import psycopg2
from psycopg2.extras import RealDictCursor
from config import Config

def get_connection():
    """Create and return a PostgreSQL connection. Supports passwordless (trust/peer) auth."""
    conn_params = {
        'host': Config.POSTGRES_HOST,
        'port': Config.POSTGRES_PORT,
        'database': Config.POSTGRES_DB,
        'user': Config.POSTGRES_USER,
    }
    # Only pass password if set (empty string can break some auth methods)
    if Config.POSTGRES_PASSWORD:
        conn_params['password'] = Config.POSTGRES_PASSWORD
    return psycopg2.connect(**conn_params)

def query_database(sql: str, params: list = None) -> dict:
    """
    Execute a SQL query on the PostgreSQL database.
    
    Args:
        sql: SQL query to execute
        params: Optional list of parameters for parameterized queries
        
    Returns:
        dict with query results
    """
    # Require host, database, and user; password is optional (trust/peer auth)
    if not Config.POSTGRES_HOST or not Config.POSTGRES_DB or not Config.POSTGRES_USER:
        return {
            'success': False,
            'error': 'Database not configured. Set POSTGRES_HOST, POSTGRES_DB, and POSTGRES_USER in .env (POSTGRES_PASSWORD is optional for passwordless auth)'
        }
    
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        
        # Check if it's a SELECT query
        if sql.strip().upper().startswith('SELECT'):
            results = cursor.fetchall()
            rows = [dict(row) for row in results]
            
            return {
                'success': True,
                'query': sql,
                'rows': rows,
                'count': len(rows)
            }
        else:
            # For INSERT, UPDATE, DELETE
            conn.commit()
            return {
                'success': True,
                'query': sql,
                'rows_affected': cursor.rowcount
            }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

def list_tables() -> dict:
    """
    List all tables in the database.
    
    Returns:
        dict with table names
    """
    sql = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name
    """
    
    try:
        result = query_database(sql)
        if result['success']:
            tables = [row['table_name'] for row in result['rows']]
            return {
                'success': True,
                'tables': tables,
                'count': len(tables)
            }
        return result
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def describe_table(table_name: str) -> dict:
    """
    Get the schema/structure of a table.
    
    Args:
        table_name: Name of the table
        
    Returns:
        dict with table schema
    """
    sql = """
        SELECT 
            column_name,
            data_type,
            is_nullable,
            column_default
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position
    """
    
    try:
        result = query_database(sql, [table_name])
        if result['success']:
            return {
                'success': True,
                'table': table_name,
                'columns': result['rows']
            }
        return result
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

# Tool definitions for Ollama
TOOLS = [
    {
        'type': 'function',
        'function': {
            'name': 'query_database',
            'description': 'Execute a SQL query on the PostgreSQL database. Use for SELECT, INSERT, UPDATE, DELETE operations.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'sql': {
                        'type': 'string',
                        'description': 'SQL query to execute'
                    },
                    'params': {
                        'type': 'array',
                        'items': {'type': 'string'},
                        'description': 'Optional parameters for parameterized queries'
                    }
                },
                'required': ['sql']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_tables',
            'description': 'List all tables in the database.',
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': []
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'describe_table',
            'description': 'Get the schema/structure of a specific table including column names and data types.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'table_name': {
                        'type': 'string',
                        'description': 'Name of the table to describe'
                    }
                },
                'required': ['table_name']
            }
        }
    }
]
