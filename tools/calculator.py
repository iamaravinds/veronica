"""Advanced calculator with symbolic math capabilities."""

import math
import sympy
import numpy as np
from sympy import sympify, N, latex

def calculate(expression: str) -> dict:
    """
    Evaluate mathematical expressions with support for complex calculations.
    
    Args:
        expression: Mathematical expression to evaluate
        
    Returns:
        dict with calculation result
    """
    try:
        # Use sympy for symbolic computation
        result = sympify(expression)
        numerical_result = N(result, 15)
        
        return {
            'success': True,
            'expression': expression,
            'result': str(numerical_result),
            'symbolic': str(result),
            'latex': latex(result)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def solve_equation(equation: str, variable: str = 'x') -> dict:
    """
    Solve algebraic equations.
    
    Args:
        equation: Equation to solve (e.g., "x**2 - 4 = 0")
        variable: Variable to solve for (default: 'x')
        
    Returns:
        dict with solutions
    """
    try:
        var = sympy.Symbol(variable)
        eq = sympify(equation.replace('=', '-(') + ')')
        solutions = sympy.solve(eq, var)
        
        return {
            'success': True,
            'equation': equation,
            'variable': variable,
            'solutions': [str(sol) for sol in solutions]
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def differentiate(expression: str, variable: str = 'x') -> dict:
    """
    Calculate derivative of an expression.
    
    Args:
        expression: Mathematical expression
        variable: Variable to differentiate with respect to
        
    Returns:
        dict with derivative
    """
    try:
        var = sympy.Symbol(variable)
        expr = sympify(expression)
        derivative = sympy.diff(expr, var)
        
        return {
            'success': True,
            'expression': expression,
            'variable': variable,
            'derivative': str(derivative),
            'latex': latex(derivative)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def integrate(expression: str, variable: str = 'x') -> dict:
    """
    Calculate integral of an expression.
    
    Args:
        expression: Mathematical expression
        variable: Variable to integrate with respect to
        
    Returns:
        dict with integral
    """
    try:
        var = sympy.Symbol(variable)
        expr = sympify(expression)
        integral = sympy.integrate(expr, var)
        
        return {
            'success': True,
            'expression': expression,
            'variable': variable,
            'integral': str(integral),
            'latex': latex(integral)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def statistics(numbers: list) -> dict:
    """
    Calculate statistical measures for a list of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        dict with statistical measures
    """
    try:
        arr = np.array(numbers)
        
        return {
            'success': True,
            'count': len(numbers),
            'mean': float(np.mean(arr)),
            'median': float(np.median(arr)),
            'std_dev': float(np.std(arr)),
            'variance': float(np.var(arr)),
            'min': float(np.min(arr)),
            'max': float(np.max(arr)),
            'sum': float(np.sum(arr))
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
            'name': 'calculate',
            'description': 'Evaluate mathematical expressions including complex calculations, trigonometry, logarithms, factorials, etc.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'expression': {
                        'type': 'string',
                        'description': 'Mathematical expression to evaluate (e.g., "sqrt(16)", "sin(pi/2)", "factorial(5)")'
                    }
                },
                'required': ['expression']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'solve_equation',
            'description': 'Solve algebraic equations for a variable.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'equation': {
                        'type': 'string',
                        'description': 'Equation to solve (e.g., "x**2 - 4 = 0")'
                    },
                    'variable': {
                        'type': 'string',
                        'description': 'Variable to solve for',
                        'default': 'x'
                    }
                },
                'required': ['equation']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'differentiate',
            'description': 'Calculate the derivative of a mathematical expression.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'expression': {
                        'type': 'string',
                        'description': 'Mathematical expression to differentiate'
                    },
                    'variable': {
                        'type': 'string',
                        'description': 'Variable to differentiate with respect to',
                        'default': 'x'
                    }
                },
                'required': ['expression']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'integrate',
            'description': 'Calculate the integral of a mathematical expression.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'expression': {
                        'type': 'string',
                        'description': 'Mathematical expression to integrate'
                    },
                    'variable': {
                        'type': 'string',
                        'description': 'Variable to integrate with respect to',
                        'default': 'x'
                    }
                },
                'required': ['expression']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'statistics',
            'description': 'Calculate statistical measures (mean, median, std dev, etc.) for a list of numbers.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'numbers': {
                        'type': 'array',
                        'items': {'type': 'number'},
                        'description': 'List of numbers to analyze'
                    }
                },
                'required': ['numbers']
            }
        }
    }
]
