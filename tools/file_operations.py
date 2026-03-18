"""File system operations tools."""

import os
import glob
from pathlib import Path
from config import Config

def is_path_allowed(path: str) -> bool:
    """Check if path is within allowed directories."""
    abs_path = os.path.abspath(path)
    for allowed_dir in Config.ALLOWED_DIRECTORIES:
        allowed_abs = os.path.abspath(allowed_dir)
        if abs_path.startswith(allowed_abs):
            return True
    return False

def read_file(filepath: str) -> dict:
    """
    Read content from a file.
    
    Args:
        filepath: Path to the file
        
    Returns:
        dict with file content
    """
    try:
        if not is_path_allowed(filepath):
            return {
                'success': False,
                'error': f'Access denied. File must be in allowed directories: {Config.ALLOWED_DIRECTORIES}'
            }
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            'success': True,
            'filepath': filepath,
            'content': content,
            'size': len(content)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def write_file(filepath: str, content: str) -> dict:
    """
    Write content to a file.
    
    Args:
        filepath: Path to the file
        content: Content to write
        
    Returns:
        dict with write result
    """
    try:
        if not is_path_allowed(filepath):
            return {
                'success': False,
                'error': f'Access denied. File must be in allowed directories: {Config.ALLOWED_DIRECTORIES}'
            }
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            'success': True,
            'filepath': filepath,
            'bytes_written': len(content)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def list_files(directory: str, pattern: str = '*') -> dict:
    """
    List files in a directory matching a pattern.
    
    Args:
        directory: Directory path
        pattern: Glob pattern (e.g., '*.txt', '**/*.py')
        
    Returns:
        dict with list of files
    """
    try:
        if not is_path_allowed(directory):
            return {
                'success': False,
                'error': f'Access denied. Directory must be in allowed directories: {Config.ALLOWED_DIRECTORIES}'
            }
        
        search_path = os.path.join(directory, pattern)
        files = glob.glob(search_path, recursive=True)
        
        # Get file info
        file_info = []
        for filepath in files:
            if os.path.isfile(filepath):
                stat = os.stat(filepath)
                file_info.append({
                    'path': filepath,
                    'name': os.path.basename(filepath),
                    'size': stat.st_size,
                    'modified': stat.st_mtime
                })
        
        return {
            'success': True,
            'directory': directory,
            'pattern': pattern,
            'files': file_info,
            'count': len(file_info)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def search_in_files(directory: str, search_term: str, pattern: str = '*.txt') -> dict:
    """
    Search for text in files within a directory.
    
    Args:
        directory: Directory path
        search_term: Text to search for
        pattern: File pattern (e.g., '*.txt')
        
    Returns:
        dict with search results
    """
    try:
        if not is_path_allowed(directory):
            return {
                'success': False,
                'error': f'Access denied. Directory must be in allowed directories: {Config.ALLOWED_DIRECTORIES}'
            }
        
        search_path = os.path.join(directory, pattern)
        files = glob.glob(search_path, recursive=True)
        
        results = []
        for filepath in files:
            if os.path.isfile(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        for line_num, line in enumerate(lines, 1):
                            if search_term.lower() in line.lower():
                                results.append({
                                    'file': filepath,
                                    'line': line_num,
                                    'content': line.strip()
                                })
                except:
                    continue
        
        return {
            'success': True,
            'search_term': search_term,
            'directory': directory,
            'matches': results,
            'count': len(results)
        }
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
            'name': 'read_file',
            'description': 'Read content from a file in allowed directories.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'filepath': {
                        'type': 'string',
                        'description': 'Path to the file to read'
                    }
                },
                'required': ['filepath']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'write_file',
            'description': 'Write content to a file in allowed directories.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'filepath': {
                        'type': 'string',
                        'description': 'Path to the file to write'
                    },
                    'content': {
                        'type': 'string',
                        'description': 'Content to write to the file'
                    }
                },
                'required': ['filepath', 'content']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_files',
            'description': 'List files in a directory matching a pattern.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'directory': {
                        'type': 'string',
                        'description': 'Directory path'
                    },
                    'pattern': {
                        'type': 'string',
                        'description': 'Glob pattern (e.g., "*.txt", "**/*.py")',
                        'default': '*'
                    }
                },
                'required': ['directory']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'search_in_files',
            'description': 'Search for text in files within a directory.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'directory': {
                        'type': 'string',
                        'description': 'Directory path'
                    },
                    'search_term': {
                        'type': 'string',
                        'description': 'Text to search for'
                    },
                    'pattern': {
                        'type': 'string',
                        'description': 'File pattern (e.g., "*.txt")',
                        'default': '*.txt'
                    }
                },
                'required': ['directory', 'search_term']
            }
        }
    }
]
