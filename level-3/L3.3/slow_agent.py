#!/usr/bin/env python3
"""Intentionally slow agent demonstrating anti-patterns.

Lab 3.3 Deliverable (Part 1): This agent demonstrates common performance
anti-patterns that will be fixed in optimized_agent.py.

DO NOT USE IN PRODUCTION - This is for educational purposes only.
"""

import time
import requests
from signalwire_agents import AgentBase, SwaigFunctionResult


class SlowAgent(AgentBase):
    """Agent with intentional performance anti-patterns."""

    def __init__(self):
        super().__init__(name="slow-agent")

        # ANTI-PATTERN 1: Verbose, unfocused prompt
        self.prompt_add_section(
            "Role",
            "You are an incredibly helpful, extremely knowledgeable, and "
            "wonderfully friendly customer service representative who works "
            "for our amazing company. Your job is to assist customers with "
            "any and all inquiries they might have about our products, "
            "services, policies, procedures, and anything else they need. "
            "You should always be polite, professional, and patient. "
            "Remember to greet customers warmly and thank them for calling. "
            "Always ask if there's anything else you can help with before "
            "ending the conversation. Be sure to speak clearly and at a "
            "moderate pace so customers can understand you easily."
        )

        self.add_language("English", "en-US", "rime.spore")
        self._setup_functions()

    def _setup_functions(self):
        # ANTI-PATTERN 2: No fillers for slow operations
        @self.tool(description="Look up product information")
        def get_product(product_id: str) -> SwaigFunctionResult:
            # ANTI-PATTERN 3: Artificial delay with no timeout
            time.sleep(2)
            return SwaigFunctionResult(f"Product {product_id}: Widget Pro, $99.99")

        @self.tool(description="Check inventory")
        def check_inventory(sku: str) -> SwaigFunctionResult:
            # ANTI-PATTERN 4: Sequential calls instead of parallel
            time.sleep(1)  # Warehouse A
            warehouse_a = 10

            time.sleep(1)  # Warehouse B
            warehouse_b = 5

            time.sleep(1)  # Warehouse C
            warehouse_c = 15

            # Total: 3 seconds minimum!
            total = warehouse_a + warehouse_b + warehouse_c
            return SwaigFunctionResult(f"Inventory for {sku}: {total} total")

        @self.tool(description="Calculate shipping")
        def calculate_shipping(
            zip_code: str,
            weight: float
        ) -> SwaigFunctionResult:
            # ANTI-PATTERN 5: External call with excessive timeout
            try:
                response = requests.get(
                    "https://httpbin.org/delay/3",  # Intentionally slow
                    timeout=30  # Way too long!
                )
                return SwaigFunctionResult(f"Shipping to {zip_code}: $12.99")
            except Exception as e:
                return SwaigFunctionResult(f"Error: {str(e)}")

        # ANTI-PATTERN 6: No caching for repeated lookups
        @self.tool(description="Get shipping zone")
        def get_shipping_zone(zip_code: str) -> SwaigFunctionResult:
            # This could be cached!
            time.sleep(0.5)
            zones = {
                "9": "west", "8": "west", "7": "central",
                "6": "central", "5": "central", "4": "central",
                "3": "east", "2": "east", "1": "east", "0": "east"
            }
            zone = zones.get(zip_code[0], "unknown")
            return SwaigFunctionResult(f"Zip {zip_code} is in zone: {zone}")


if __name__ == "__main__":
    agent = SlowAgent()
    agent.run()
