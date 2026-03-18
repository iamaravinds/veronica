"""Weather information tool using OpenWeatherMap API."""

import requests
from config import Config

def get_weather(city: str, units: str = 'metric') -> dict:
    """
    Get current weather information for a city.
    
    Args:
        city: City name
        units: Units for temperature (metric, imperial, standard)
        
    Returns:
        dict with weather information
    """
    if not Config.OPENWEATHER_API_KEY:
        return {
            'success': False,
            'error': 'OpenWeather API key not configured. Get one free at https://openweathermap.org/api'
        }
    
    try:
        url = 'https://api.openweathermap.org/data/2.5/weather'
        params = {
            'q': city,
            'appid': Config.OPENWEATHER_API_KEY,
            'units': units
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        temp_unit = '°C' if units == 'metric' else ('°F' if units == 'imperial' else 'K')
        speed_unit = 'm/s' if units == 'metric' else 'mph'
        
        return {
            'success': True,
            'city': data['name'],
            'country': data['sys']['country'],
            'temperature': f"{data['main']['temp']}{temp_unit}",
            'feels_like': f"{data['main']['feels_like']}{temp_unit}",
            'description': data['weather'][0]['description'],
            'humidity': f"{data['main']['humidity']}%",
            'wind_speed': f"{data['wind']['speed']} {speed_unit}",
            'pressure': f"{data['main']['pressure']} hPa"
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def get_forecast(city: str, days: int = 3, units: str = 'metric') -> dict:
    """
    Get weather forecast for a city.
    
    Args:
        city: City name
        days: Number of days for forecast (1-5)
        units: Units for temperature (metric, imperial, standard)
        
    Returns:
        dict with forecast information
    """
    if not Config.OPENWEATHER_API_KEY:
        return {
            'success': False,
            'error': 'OpenWeather API key not configured. Get one free at https://openweathermap.org/api'
        }
    
    try:
        url = 'https://api.openweathermap.org/data/2.5/forecast'
        params = {
            'q': city,
            'appid': Config.OPENWEATHER_API_KEY,
            'units': units,
            'cnt': days * 8
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        temp_unit = '°C' if units == 'metric' else ('°F' if units == 'imperial' else 'K')
        
        forecasts = []
        for item in data['list'][::8]:
            forecasts.append({
                'date': item['dt_txt'],
                'temperature': f"{item['main']['temp']}{temp_unit}",
                'description': item['weather'][0]['description'],
                'humidity': f"{item['main']['humidity']}%"
            })
        
        return {
            'success': True,
            'city': data['city']['name'],
            'country': data['city']['country'],
            'forecasts': forecasts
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
            'name': 'get_weather',
            'description': 'Get current weather information for a city including temperature, conditions, humidity, and wind.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'city': {
                        'type': 'string',
                        'description': 'City name'
                    },
                    'units': {
                        'type': 'string',
                        'enum': ['metric', 'imperial'],
                        'description': 'Temperature units (metric for Celsius, imperial for Fahrenheit)',
                        'default': 'metric'
                    }
                },
                'required': ['city']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'get_forecast',
            'description': 'Get weather forecast for upcoming days.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'city': {
                        'type': 'string',
                        'description': 'City name'
                    },
                    'days': {
                        'type': 'integer',
                        'description': 'Number of days for forecast (1-5)',
                        'default': 3
                    },
                    'units': {
                        'type': 'string',
                        'enum': ['metric', 'imperial'],
                        'description': 'Temperature units',
                        'default': 'metric'
                    }
                },
                'required': ['city']
            }
        }
    }
]
