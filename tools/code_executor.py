"""Safe Python code execution tool."""

import subprocess
import tempfile
import os
from config import Config

def execute_python_code(code: str, timeout: int = None) -> dict:
    """
    Safely execute Python code in a subprocess.
    
    Args:
        code: Python code to execute
        timeout: Timeout in seconds (uses config default if not specified)
        
    Returns:
        dict with execution result
    """
    if timeout is None:
        timeout = Config.CODE_TIMEOUT
    
    try:
        # Create a temporary file for the code
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        # Execute the code
        result = subprocess.run(
            ['python3', temp_file],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        # Clean up
        os.unlink(temp_file)
        
        return {
            'success': result.returncode == 0,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'return_code': result.returncode
        }
        
    except subprocess.TimeoutExpired:
        if 'temp_file' in locals():
            os.unlink(temp_file)
        return {
            'success': False,
            'error': f'Code execution timed out after {timeout} seconds'
        }
    except Exception as e:
        if 'temp_file' in locals() and os.path.exists(temp_file):
            os.unlink(temp_file)
        return {
            'success': False,
            'error': str(e)
        }

# Tool definitions for Ollama
TOOLS = [
    {
        'type': 'function',
        'function': {
            'name': 'execute_python_code',
            'description': 'Execute Python code safely in a subprocess. Returns stdout, stderr, and return code.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'code': {
                        'type': 'string',
                        'description': 'Python code to execute'
                    },
                    'timeout': {
                        'type': 'integer',
                        'description': 'Timeout in seconds (default: 30)',
                        'default': 30
                    }
                },
                'required': ['code']
            }
        }
    }
]
