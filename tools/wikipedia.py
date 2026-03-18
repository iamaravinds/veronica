"""Wikipedia search tool."""

import wikipediaapi

def search_wikipedia(query: str, sentences: int = 3) -> dict:
    """
    Search Wikipedia and get article summary.
    
    Args:
        query: Search query
        sentences: Number of sentences to return in summary
        
    Returns:
        dict with Wikipedia article info
    """
    try:
        wiki = wikipediaapi.Wikipedia('OllamaTools/1.0', 'en')
        page = wiki.page(query)
        
        if not page.exists():
            return {
                'success': False,
                'error': f'No Wikipedia article found for "{query}"'
            }
        
        # Get summary (first N sentences)
        summary_text = page.summary
        sentences_list = summary_text.split('. ')
        summary = '. '.join(sentences_list[:sentences]) + '.'
        
        return {
            'success': True,
            'title': page.title,
            'summary': summary,
            'url': page.fullurl
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def get_wikipedia_full(query: str) -> dict:
    """
    Get full Wikipedia article content.
    
    Args:
        query: Article title
        
    Returns:
        dict with full article content
    """
    try:
        wiki = wikipediaapi.Wikipedia('OllamaTools/1.0', 'en')
        page = wiki.page(query)
        
        if not page.exists():
            return {
                'success': False,
                'error': f'No Wikipedia article found for "{query}"'
            }
        
        # Limit content length
        content = page.text
        if len(content) > 10000:
            content = content[:10000] + '...'
        
        return {
            'success': True,
            'title': page.title,
            'content': content,
            'url': page.fullurl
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
            'name': 'search_wikipedia',
            'description': 'Search Wikipedia and get article summary for quick information lookup.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'query': {
                        'type': 'string',
                        'description': 'Search query or article title'
                    },
                    'sentences': {
                        'type': 'integer',
                        'description': 'Number of sentences to return in summary',
                        'default': 3
                    }
                },
                'required': ['query']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'get_wikipedia_full',
            'description': 'Get full Wikipedia article content for detailed information.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'query': {
                        'type': 'string',
                        'description': 'Article title'
                    }
                },
                'required': ['query']
            }
        }
    }
]
