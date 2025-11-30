#!/usr/bin/env python3
"""Custom weather skill using SkillBase.

Lab 2.4 Deliverable: Demonstrates creating a custom skill with
configuration options and multiple tools.
"""

from signalwire_agents.core.skill_base import SkillBase


class WeatherSkill(SkillBase):
    """Configurable skill for weather lookups."""

    SKILL_NAME = "weather_lookup"
    SKILL_DESCRIPTION = "Look up weather information for cities"
    SKILL_VERSION = "1.0.0"

    @classmethod
    def get_parameter_schema(cls):
        """Define skill parameters."""
        schema = super().get_parameter_schema()
        schema.update({
            "units": {
                "type": "string",
                "description": "Temperature units (fahrenheit or celsius)",
                "default": "fahrenheit",
                "enum": ["fahrenheit", "celsius"]
            },
            "include_humidity": {
                "type": "boolean",
                "description": "Include humidity in weather reports",
                "default": True
            },
            "include_forecast": {
                "type": "boolean",
                "description": "Include forecast information",
                "default": False
            }
        })
        return schema

    # Default configuration
    DEFAULT_CONFIG = {
        "units": "fahrenheit",  # or "celsius"
        "include_humidity": True,
        "include_forecast": False
    }

    # Simulated weather data
    WEATHER_DATA = {
        "new york": {"temp_f": 45, "temp_c": 7, "condition": "cloudy", "humidity": 65},
        "los angeles": {"temp_f": 72, "temp_c": 22, "condition": "sunny", "humidity": 40},
        "chicago": {"temp_f": 38, "temp_c": 3, "condition": "windy", "humidity": 55},
        "miami": {"temp_f": 82, "temp_c": 28, "condition": "sunny", "humidity": 75},
        "seattle": {"temp_f": 52, "temp_c": 11, "condition": "rainy", "humidity": 80},
        "denver": {"temp_f": 35, "temp_c": 2, "condition": "snowy", "humidity": 45},
        "boston": {"temp_f": 42, "temp_c": 6, "condition": "partly cloudy", "humidity": 60},
        "san francisco": {"temp_f": 58, "temp_c": 14, "condition": "foggy", "humidity": 70},
    }

    def setup(self) -> bool:
        """Initialize the skill configuration."""
        # Merge default config with provided params
        self.config = {**self.DEFAULT_CONFIG, **self.params}
        self.units = self.config.get("units", "fahrenheit")
        self.include_humidity = self.config.get("include_humidity", True)
        return True

    def register_tools(self) -> None:
        """Register SWAIG tools for weather lookups."""

        def get_weather(args, raw_data):
            """Get weather for a specific city."""
            city = args.get("city", "")
            city_lower = city.lower()
            weather = self.WEATHER_DATA.get(city_lower)

            if not weather:
                return f"Weather data not available for {city}"

            # Format based on configuration
            if self.units == "celsius":
                temp = f"{weather['temp_c']}°C"
            else:
                temp = f"{weather['temp_f']}°F"

            result = f"Weather in {city}: {temp}, {weather['condition']}"

            if self.include_humidity:
                result += f", {weather['humidity']}% humidity"

            return result

        self.define_tool(
            name="get_weather",
            description="Get current weather for a city",
            parameters={
                "city": {
                    "type": "string",
                    "description": "City name"
                }
            },
            handler=get_weather
        )

        def list_weather_cities(args, raw_data):
            """List all cities with weather data."""
            cities = list(self.WEATHER_DATA.keys())
            return f"Available cities: {', '.join(c.title() for c in cities)}"

        self.define_tool(
            name="list_weather_cities",
            description="List cities with available weather data",
            parameters={},
            handler=list_weather_cities
        )

        def compare_weather(args, raw_data):
            """Compare weather between two cities."""
            city1 = args.get("city1", "")
            city2 = args.get("city2", "")
            w1 = self.WEATHER_DATA.get(city1.lower())
            w2 = self.WEATHER_DATA.get(city2.lower())

            if not w1:
                return f"Weather data not available for {city1}"
            if not w2:
                return f"Weather data not available for {city2}"

            if self.units == "celsius":
                t1, t2 = w1['temp_c'], w2['temp_c']
                unit = "°C"
            else:
                t1, t2 = w1['temp_f'], w2['temp_f']
                unit = "°F"

            diff = abs(t1 - t2)
            warmer = city1 if t1 > t2 else city2

            return (
                f"{city1.title()}: {t1}{unit}, {w1['condition']}. "
                f"{city2.title()}: {t2}{unit}, {w2['condition']}. "
                f"{warmer.title()} is {diff}{unit} warmer."
            )

        self.define_tool(
            name="compare_weather",
            description="Compare weather between two cities",
            parameters={
                "city1": {"type": "string", "description": "First city"},
                "city2": {"type": "string", "description": "Second city"}
            },
            handler=compare_weather
        )
