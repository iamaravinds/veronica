"""Central tool registry for all available tools."""

import importlib
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import all tool modules
from tools import (
    web_search,
    news_aggregator,
    calculator,
    database,
    task_manager,
    weather,
    wikipedia,
    file_operations,
    code_executor
)

# Tool function mapping
TOOL_FUNCTIONS = {
    # Web Search
    'search_web': web_search.search_web,
    'fetch_webpage': web_search.fetch_webpage,
    
    # News
    'get_top_news': news_aggregator.get_top_news,
    'search_news': news_aggregator.search_news,
    'get_rss_feeds': news_aggregator.get_rss_feeds,
    
    # Calculator
    'calculate': calculator.calculate,
    'solve_equation': calculator.solve_equation,
    'differentiate': calculator.differentiate,
    'integrate': calculator.integrate,
    'statistics': calculator.statistics,
    
    # Database
    'query_database': database.query_database,
    'list_tables': database.list_tables,
    'describe_table': database.describe_table,
    
    # Task Manager
    'create_task': task_manager.create_task,
    'list_tasks': task_manager.list_tasks,
    'update_task': task_manager.update_task,
    'delete_task': task_manager.delete_task,
    
    # Weather
    'get_weather': weather.get_weather,
    'get_forecast': weather.get_forecast,
    
    # Wikipedia
    'search_wikipedia': wikipedia.search_wikipedia,
    'get_wikipedia_full': wikipedia.get_wikipedia_full,
    
    # File Operations
    'read_file': file_operations.read_file,
    'write_file': file_operations.write_file,
    'list_files': file_operations.list_files,
    'search_in_files': file_operations.search_in_files,
    
    # Code Execution
    'execute_python_code': code_executor.execute_python_code,
}

def get_all_tools():
    """Get all tool definitions for Ollama."""
    all_tools = []
    
    tool_modules = [
        web_search,
        news_aggregator,
        calculator,
        database,
        task_manager,
        weather,
        wikipedia,
        file_operations,
        code_executor
    ]
    
    for module in tool_modules:
        if hasattr(module, 'TOOLS'):
            all_tools.extend(module.TOOLS)
    
    return all_tools

def execute_tool(tool_name: str, arguments: dict):
    """
    Execute a tool function by name with given arguments.
    
    Args:
        tool_name: Name of the tool function
        arguments: Dictionary of arguments
        
    Returns:
        Tool execution result
    """
    if tool_name not in TOOL_FUNCTIONS:
        return {
            'success': False,
            'error': f'Unknown tool: {tool_name}'
        }
    
    try:
        func = TOOL_FUNCTIONS[tool_name]
        result = func(**arguments)
        return result
    except Exception as e:
        return {
            'success': False,
            'error': f'Tool execution error: {str(e)}'
        }

def get_tool_categories():
    """Get tools organized by category."""
    return {
        'Web & Search': ['search_web', 'fetch_webpage', 'search_wikipedia', 'get_wikipedia_full'],
        'News & RSS': ['get_top_news', 'search_news', 'get_rss_feeds'],
        'Mathematics': ['calculate', 'solve_equation', 'differentiate', 'integrate', 'statistics'],
        'Database': ['query_database', 'list_tables', 'describe_table'],
        'Task Management': ['create_task', 'list_tasks', 'update_task', 'delete_task'],
        'Weather': ['get_weather', 'get_forecast'],
        'File System': ['read_file', 'write_file', 'list_files', 'search_in_files'],
        'Code Execution': ['execute_python_code']
    }
