"""Task management system using SQLite."""

import sqlite3
import os
from datetime import datetime
from config import Config

def init_task_db():
    """Initialize the task database."""
    os.makedirs(os.path.dirname(Config.TASK_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(Config.TASK_DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending',
            priority TEXT DEFAULT 'medium',
            due_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            completed_at TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def create_task(title: str, description: str = '', priority: str = 'medium', due_date: str = None) -> dict:
    """
    Create a new task.
    
    Args:
        title: Task title
        description: Task description
        priority: Priority level (low, medium, high)
        due_date: Due date in YYYY-MM-DD format
        
    Returns:
        dict with created task info
    """
    try:
        init_task_db()
        conn = sqlite3.connect(Config.TASK_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tasks (title, description, priority, due_date)
            VALUES (?, ?, ?, ?)
        ''', (title, description, priority, due_date))
        
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'task_id': task_id,
            'title': title,
            'priority': priority,
            'due_date': due_date
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def list_tasks(status: str = None, priority: str = None) -> dict:
    """
    List tasks with optional filters.
    
    Args:
        status: Filter by status (pending, in_progress, completed)
        priority: Filter by priority (low, medium, high)
        
    Returns:
        dict with list of tasks
    """
    try:
        init_task_db()
        conn = sqlite3.connect(Config.TASK_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = 'SELECT * FROM tasks WHERE 1=1'
        params = []
        
        if status:
            query += ' AND status = ?'
            params.append(status)
        
        if priority:
            query += ' AND priority = ?'
            params.append(priority)
        
        query += ' ORDER BY created_at DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        tasks = []
        for row in rows:
            tasks.append({
                'id': row['id'],
                'title': row['title'],
                'description': row['description'],
                'status': row['status'],
                'priority': row['priority'],
                'due_date': row['due_date'],
                'created_at': row['created_at'],
                'completed_at': row['completed_at']
            })
        
        conn.close()
        
        return {
            'success': True,
            'tasks': tasks,
            'count': len(tasks)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def update_task(task_id: int, title: str = None, status: str = None, priority: str = None, description: str = None) -> dict:
    """
    Update an existing task.
    
    Args:
        task_id: ID of the task to update
        title: New title
        status: New status (pending, in_progress, completed)
        priority: New priority (low, medium, high)
        description: New description
        
    Returns:
        dict with update result
    """
    try:
        init_task_db()
        conn = sqlite3.connect(Config.TASK_DB_PATH)
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if title is not None:
            updates.append('title = ?')
            params.append(title)
        
        if status:
            updates.append('status = ?')
            params.append(status)
            if status == 'completed':
                updates.append('completed_at = ?')
                params.append(datetime.now().isoformat())
        
        if priority:
            updates.append('priority = ?')
            params.append(priority)
        
        if description is not None:
            updates.append('description = ?')
            params.append(description)
        
        if not updates:
            return {
                'success': False,
                'error': 'No fields to update'
            }
        
        params.append(task_id)
        query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
        
        cursor.execute(query, params)
        conn.commit()
        
        if cursor.rowcount == 0:
            conn.close()
            return {
                'success': False,
                'error': f'Task with ID {task_id} not found'
            }
        
        conn.close()
        
        return {
            'success': True,
            'task_id': task_id,
            'updated_fields': len(updates)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def delete_task(task_id: int) -> dict:
    """
    Delete a task.
    
    Args:
        task_id: ID of the task to delete
        
    Returns:
        dict with deletion result
    """
    try:
        init_task_db()
        conn = sqlite3.connect(Config.TASK_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        conn.commit()
        
        if cursor.rowcount == 0:
            conn.close()
            return {
                'success': False,
                'error': f'Task with ID {task_id} not found'
            }
        
        conn.close()
        
        return {
            'success': True,
            'task_id': task_id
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
            'name': 'create_task',
            'description': 'Create a new task in the task manager.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'title': {
                        'type': 'string',
                        'description': 'Task title'
                    },
                    'description': {
                        'type': 'string',
                        'description': 'Task description'
                    },
                    'priority': {
                        'type': 'string',
                        'enum': ['low', 'medium', 'high'],
                        'description': 'Task priority',
                        'default': 'medium'
                    },
                    'due_date': {
                        'type': 'string',
                        'description': 'Due date in YYYY-MM-DD format'
                    }
                },
                'required': ['title']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'list_tasks',
            'description': 'List all tasks with optional filtering by status or priority.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'status': {
                        'type': 'string',
                        'enum': ['pending', 'in_progress', 'completed'],
                        'description': 'Filter by status'
                    },
                    'priority': {
                        'type': 'string',
                        'enum': ['low', 'medium', 'high'],
                        'description': 'Filter by priority'
                    }
                },
                'required': []
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'update_task',
            'description': 'Update an existing task status, priority, or description.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'task_id': {
                        'type': 'integer',
                        'description': 'ID of the task to update'
                    },
                    'title': {
                        'type': 'string',
                        'description': 'New title'
                    },
                    'status': {
                        'type': 'string',
                        'enum': ['pending', 'in_progress', 'completed'],
                        'description': 'New status'
                    },
                    'priority': {
                        'type': 'string',
                        'enum': ['low', 'medium', 'high'],
                        'description': 'New priority'
                    },
                    'description': {
                        'type': 'string',
                        'description': 'New description'
                    }
                },
                'required': ['task_id']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'delete_task',
            'description': 'Delete a task from the task manager.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'task_id': {
                        'type': 'integer',
                        'description': 'ID of the task to delete'
                    }
                },
                'required': ['task_id']
            }
        }
    }
]
