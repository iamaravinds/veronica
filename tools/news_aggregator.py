"""News aggregation tool using NewsAPI and RSS feeds."""

import requests
import feedparser
from datetime import datetime
from config import Config

def get_top_news(category: str = 'general', country: str = 'us', limit: int = 5) -> dict:
    """
    Get top news headlines using NewsAPI.
    
    Args:
        category: News category (general, business, technology, science, health, sports, entertainment)
        country: Country code (us, gb, ca, au, etc.)
        limit: Number of articles to return
        
    Returns:
        dict with news articles
    """
    if not Config.NEWSAPI_KEY:
        return {
            'success': False,
            'error': 'NewsAPI key not configured. Get one free at https://newsapi.org/'
        }
    
    try:
        url = f'https://newsapi.org/v2/top-headlines'
        params = {
            'apiKey': Config.NEWSAPI_KEY,
            'category': category,
            'country': country,
            'pageSize': limit
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        articles = []
        for article in data.get('articles', []):
            articles.append({
                'title': article.get('title', ''),
                'description': article.get('description', ''),
                'url': article.get('url', ''),
                'source': article.get('source', {}).get('name', ''),
                'published_at': article.get('publishedAt', '')
            })
        
        return {
            'success': True,
            'category': category,
            'country': country,
            'articles': articles,
            'count': len(articles)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def search_news(query: str, limit: int = 5) -> dict:
    """
    Search for news articles by keyword.
    
    Args:
        query: Search query
        limit: Number of articles to return
        
    Returns:
        dict with news articles
    """
    if not Config.NEWSAPI_KEY:
        return {
            'success': False,
            'error': 'NewsAPI key not configured. Get one free at https://newsapi.org/'
        }
    
    try:
        url = f'https://newsapi.org/v2/everything'
        params = {
            'apiKey': Config.NEWSAPI_KEY,
            'q': query,
            'sortBy': 'publishedAt',
            'pageSize': limit
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        articles = []
        for article in data.get('articles', []):
            articles.append({
                'title': article.get('title', ''),
                'description': article.get('description', ''),
                'url': article.get('url', ''),
                'source': article.get('source', {}).get('name', ''),
                'published_at': article.get('publishedAt', '')
            })
        
        return {
            'success': True,
            'query': query,
            'articles': articles,
            'count': len(articles)
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def get_rss_feeds(feed_urls: list = None) -> dict:
    """
    Fetch and parse RSS feeds.
    
    Args:
        feed_urls: List of RSS feed URLs (uses config if not provided)
        
    Returns:
        dict with feed entries
    """
    if feed_urls is None:
        feed_urls = Config.RSS_FEEDS
    
    if not feed_urls:
        return {
            'success': False,
            'error': 'No RSS feeds configured'
        }
    
    try:
        all_entries = []
        
        for feed_url in feed_urls:
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries[:5]:
                    all_entries.append({
                        'title': entry.get('title', ''),
                        'link': entry.get('link', ''),
                        'summary': entry.get('summary', ''),
                        'published': entry.get('published', ''),
                        'source': feed.feed.get('title', feed_url)
                    })
            except Exception as e:
                continue
        
        # Sort by published date (newest first)
        all_entries.sort(key=lambda x: x.get('published', ''), reverse=True)
        
        return {
            'success': True,
            'entries': all_entries,
            'count': len(all_entries)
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
            'name': 'get_top_news',
            'description': 'Get top news headlines by category and country.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'category': {
                        'type': 'string',
                        'description': 'News category',
                        'enum': ['general', 'business', 'technology', 'science', 'health', 'sports', 'entertainment'],
                        'default': 'general'
                    },
                    'country': {
                        'type': 'string',
                        'description': 'Country code (us, gb, ca, au, etc.)',
                        'default': 'us'
                    },
                    'limit': {
                        'type': 'integer',
                        'description': 'Number of articles to return',
                        'default': 5
                    }
                },
                'required': []
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'search_news',
            'description': 'Search for news articles by keyword or topic.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'query': {
                        'type': 'string',
                        'description': 'Search query or keyword'
                    },
                    'limit': {
                        'type': 'integer',
                        'description': 'Number of articles to return',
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
            'name': 'get_rss_feeds',
            'description': 'Get latest entries from configured RSS feeds.',
            'parameters': {
                'type': 'object',
                'properties': {},
                'required': []
            }
        }
    }
]
