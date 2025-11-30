#!/usr/bin/env python3
"""Hello World agent using class-based pattern.

Lab 1.2 Deliverable: Demonstrates the class-based approach to creating
a SignalWire AI agent, which provides better organization for larger agents.
"""

from signalwire_agents import AgentBase


class HelloAgent(AgentBase):
    """A friendly greeting agent."""

    def __init__(self):
        super().__init__(name="hello-class-agent")
        self._configure_prompt()
        self._configure_voice()

    def _configure_prompt(self):
        """Set up the agent's prompt."""
        self.prompt_add_section(
            "Role",
            "You are a friendly assistant. When someone calls, "
            "greet them warmly and ask how you can help today."
        )

    def _configure_voice(self):
        """Set up voice and language."""
        self.add_language("English", "en-US", "rime.spore")


if __name__ == "__main__":
    agent = HelloAgent()
    agent.run()
