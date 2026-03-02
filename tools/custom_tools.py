"""
Custom tools for the Pydantic AI Telegram Bot.

This module provides additional tools beyond the built-in Pydantic AI tools.
"""

import asyncio
import datetime
import json
import re
from typing import Dict, Any, Optional, Union
from urllib.parse import urlencode
import httpx


class CalculatorTool:
    """A tool for performing mathematical calculations."""
    
    def __init__(self):
        self.name = "calculator"
        self.description = "Perform mathematical calculations safely"
    
    async def calculate(self, expression: str) -> str:
        """
        Calculate a mathematical expression safely.
        
        Args:
            expression: Mathematical expression to evaluate
            
        Returns:
            Result of the calculation
        """
        try:
            # Basic safety check - only allow numbers, operators, and parentheses
            if not re.match(r'^[\d\+\-\*\/\.\(\)\s]+$', expression):
                return "❌ Invalid characters in expression. Only numbers, +, -, *, /, and parentheses are allowed."
            
            # Evaluate the expression
            result = eval(expression)
            
            return f"🧮 **Calculation Result:**\n`{expression} = {result}`"
            
        except ZeroDivisionError:
            return "❌ Error: Division by zero"
        except SyntaxError:
            return "❌ Error: Invalid syntax in expression"
        except Exception as e:
            return f"❌ Error calculating expression: {str(e)}"


class DateTimeTool:
    """A tool for date and time operations."""
    
    def __init__(self):
        self.name = "datetime"
        self.description = "Get current date, time, and perform date calculations"
    
    async def get_current_time(self, timezone: str = "UTC") -> str:
        """Get current time for specified timezone."""
        try:
            now = datetime.datetime.now()
            
            if timezone.upper() == "UTC":
                utc_time = datetime.datetime.utcnow()
                return f"🕐 **Current UTC Time:**\n{utc_time.strftime('%Y-%m-%d %H:%M:%S UTC')}"
            else:
                return f"🕐 **Current Local Time:**\n{now.strftime('%Y-%m-%d %H:%M:%S')}"
                
        except Exception as e:
            return f"❌ Error getting time: {str(e)}"
    
    async def calculate_date_difference(self, date1: str, date2: str) -> str:
        """Calculate the difference between two dates."""
        try:
            # Parse dates (assuming YYYY-MM-DD format)
            d1 = datetime.datetime.strptime(date1, "%Y-%m-%d")
            d2 = datetime.datetime.strptime(date2, "%Y-%m-%d")
            
            difference = abs((d2 - d1).days)
            
            return f"📅 **Date Difference:**\nBetween {date1} and {date2}: {difference} days"
            
        except ValueError:
            return "❌ Invalid date format. Please use YYYY-MM-DD format."
        except Exception as e:
            return f"❌ Error calculating date difference: {str(e)}"
    
    async def add_days_to_date(self, date: str, days: int) -> str:
        """Add days to a date."""
        try:
            d = datetime.datetime.strptime(date, "%Y-%m-%d")
            result_date = d + datetime.timedelta(days=days)
            
            return f"📅 **Date Calculation:**\n{date} + {days} days = {result_date.strftime('%Y-%m-%d')}"
            
        except ValueError:
            return "❌ Invalid date format. Please use YYYY-MM-DD format."
        except Exception as e:
            return f"❌ Error calculating date: {str(e)}"


class WeatherTool:
    """A tool for getting weather information (requires API key)."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.name = "weather"
        self.description = "Get weather information for a location"
        self.api_key = api_key
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    async def get_weather(self, location: str) -> str:
        """
        Get weather information for a location.
        
        Args:
            location: City name or coordinates
            
        Returns:
            Weather information
        """
        if not self.api_key:
            return "❌ Weather tool requires an OpenWeatherMap API key. Please configure it in the environment variables."
        
        try:
            params = {
                'q': location,
                'appid': self.api_key,
                'units': 'metric'  # Use Celsius
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                
                data = response.json()
                
                weather = data['weather'][0]['description'].title()
                temp = data['main']['temp']
                feels_like = data['main']['feels_like']
                humidity = data['main']['humidity']
                city = data['name']
                country = data['sys']['country']
                
                result = f"""🌤️ **Weather in {city}, {country}:**
                
• Condition: {weather}
• Temperature: {temp}°C (feels like {feels_like}°C)
• Humidity: {humidity}%

*Data from OpenWeatherMap*"""
                
                return result
                
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return f"❌ Location '{location}' not found."
            return f"❌ Weather API error: {e.response.status_code}"
        except Exception as e:
            return f"❌ Error getting weather: {str(e)}"


class JSONFormatterTool:
    """A tool for formatting and validating JSON."""
    
    def __init__(self):
        self.name = "json_formatter"
        self.description = "Format and validate JSON data"
    
    async def format_json(self, json_string: str) -> str:
        """Format JSON string."""
        try:
            data = json.loads(json_string)
            formatted = json.dumps(data, indent=2, ensure_ascii=False)
            
            return f"✅ **Formatted JSON:**\n```json\n{formatted}\n```"
            
        except json.JSONDecodeError as e:
            return f"❌ Invalid JSON: {str(e)}"
        except Exception as e:
            return f"❌ Error formatting JSON: {str(e)}"
    
    async def validate_json(self, json_string: str) -> str:
        """Validate JSON string."""
        try:
            json.loads(json_string)
            return "✅ JSON is valid!"
            
        except json.JSONDecodeError as e:
            return f"❌ Invalid JSON: {str(e)}"
        except Exception as e:
            return f"❌ Error validating JSON: {str(e)}"


# Tool instances
calculator_tool = CalculatorTool()
datetime_tool = DateTimeTool()
weather_tool = WeatherTool()  # API key can be set via environment variable
json_formatter_tool = JSONFormatterTool()
