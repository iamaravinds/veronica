"""Web search and browsing tools using DuckDuckGo."""

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

def search_web(query: str, max_results: int = 5) -> dict:
    """
    Search the web using DuckDuckGo.
    
    Args:
        query: Search query string
        max_results: Maximum number of results to return (default: 5)
        
    Returns:
        dict with search results
    """
    try:
        results = DDGS().text(query, max_results=max_results)
        
        formatted_results = []
        for r in results:
            formatted_results.append({
                'title': r.get('title', ''),
                'url': r.get('href', ''),
                'snippet': r.get('body', '')
            })
        
        return {
            'success': True,
            'query': query,
            'results': formatted_results,
            'count': len(formatted_results)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def fetch_webpage(url: str) -> dict:
    """
    Fetch and extract text content from a webpage.
    
    Args:
        url: URL of the webpage to fetch
        
    Returns:
        dict with webpage content
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # Limit text length
        if len(text) > 5000:
            text = text[:5000] + '...'
        
        return {
            'success': True,
            'url': url,
            'title': soup.title.string if soup.title else '',
            'content': text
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
            'name': 'search_web',
            'description': 'Search the internet for factual information. Use this WHENEVER the user asks about dates, releases, current events, people, products, or any fact you are unsure about. Do not say "I don\'t know" without searching first. Returns titles, URLs, and snippets. You MUST cite each source by including its URL when using results (e.g. [Title](url) or Source: url).',
            'parameters': {
                'type': 'object',
                'properties': {
                    'query': {
                        'type': 'string',
                        'description': 'The search query'
                    },
                    'max_results': {
                        'type': 'integer',
                        'description': 'Maximum number of results to return (default: 5)',
                        'default': 5
                    }
                },
                'required': ['query']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'fetch_webpage',
            'description': 'Fetch and extract text content from a specific webpage URL.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'url': {
                        'type': 'string',
                        'description': 'The URL of the webpage to fetch'
                    }
                },
                'required': ['url']
            }
        }
    }
]
