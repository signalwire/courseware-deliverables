#!/usr/bin/env python3
"""Agent using custom weather skill.

Lab 2.4 Deliverable: Demonstrates creating and using a custom skill
with configuration options.
"""

import sys
import os

# Add current directory to path for local skill import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from signalwire_agents import AgentBase, register_skill
from weather_skill import WeatherSkill

# Register the custom skill so it can be used by name
register_skill(WeatherSkill)


class WeatherAgent(AgentBase):
    """Agent that uses the custom weather skill."""

    def __init__(self):
        super().__init__(name="weather-agent")

        self.prompt_add_section(
            "Role",
            "You are a weather information assistant. "
            "Help users check weather conditions in various cities."
        )

        self.prompt_add_section(
            "Instructions",
            bullets=[
                "Use the weather skill to look up conditions",
                "If city not found, suggest available cities",
                "Provide helpful weather-related advice",
                "Can compare weather between cities"
            ]
        )

        self.add_language("English", "en-US", "rime.spore")

        # Add custom weather skill by name (registered above)
        self.add_skill(
            "weather_lookup",
            {
                "units": "fahrenheit",
                "include_humidity": True
            }
        )


class MetricWeatherAgent(AgentBase):
    """Weather agent configured for metric units."""

    def __init__(self):
        super().__init__(name="metric-weather-agent")

        self.prompt_add_section(
            "Role",
            "You are a weather assistant using metric units."
        )

        self.add_language("English", "en-US", "rime.spore")

        # Add custom weather skill with Celsius
        self.add_skill(
            "weather_lookup",
            {
                "units": "celsius",
                "include_humidity": True
            }
        )


if __name__ == "__main__":
    agent = WeatherAgent()
    agent.run()
