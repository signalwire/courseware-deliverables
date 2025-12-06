#!/usr/bin/env python3
"""Gateway agent for enterprise contact center.

Capstone Deliverable: Main entry point handling call routing,
caller verification, and transfer to specialist agents.

Environment variables:
    SWML_BASIC_AUTH_USER: Basic auth username (auto-detected by SDK)
    SWML_BASIC_AUTH_PASSWORD: Basic auth password (auto-detected by SDK)
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from signalwire_agents import AgentBase, SwaigFunctionResult
from shared.auth import verify_customer, hash_pin
from shared.logging_config import get_logger, log_security_event
from shared.metrics import record_function_call, record_transfer

logger = get_logger("gateway")


class GatewayAgent(AgentBase):
    """Gateway agent for call routing and verification."""

    # Simulated customer database
    CUSTOMERS = {
        "+15551234567": {
            "id": "C001",
            "name": "John Smith",
            "pin_hash": hash_pin("1234")
        },
        "+15559876543": {
            "id": "C002",
            "name": "Jane Doe",
            "pin_hash": hash_pin("5678")
        }
    }

    MAX_ATTEMPTS = 3

    def __init__(self):
        super().__init__(name="gateway-agent", route="/gateway")

        self._configure_prompts()
        self.add_language("English", "en-US", "rime.spore")
        self._setup_functions()

        logger.info("Gateway agent initialized")

    def _configure_prompts(self):
        self.prompt_add_section(
            "Role",
            "Contact center gateway. Verify callers and route to specialists."
        )

        self.prompt_add_section(
            "Departments",
            bullets=[
                "Orders: Order status, returns, tracking",
                "Support: Technical issues, troubleshooting"
            ]
        )

        self.prompt_add_section(
            "Security",
            bullets=[
                "Verify identity before account access",
                "Pause recording for PIN entry",
                "Never reveal full account numbers"
            ]
        )

    def _setup_functions(self):
        @self.tool(description="Identify caller by phone")
        def identify_caller(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            raw_data = raw_data or {}
            caller_id = raw_data.get("caller_id_number", "")
            call_id = raw_data.get("call_id", "unknown")

            customer = self.CUSTOMERS.get(caller_id)

            if customer:
                log_security_event("CALLER_IDENTIFIED", {
                    "call_id": call_id,
                    "customer_id": customer["id"]
                })

                return (
                    SwaigFunctionResult(
                        f"Hello {customer['name']}! "
                        "Please verify your PIN for security."
                    )
                    .stop_record_call(control_id="main")
                    .update_global_data({
                        "pending_customer": customer["id"],
                        "pending_name": customer["name"],
                        "pending_pin_hash": customer["pin_hash"],
                        "pin_attempts": 0
                    })
                )

            return SwaigFunctionResult(
                "Welcome! I'll need to verify your account. "
                "What is your account number or phone number?"
            )

        @self.tool(
            description="Verify PIN",
            parameters={
                "type": "object",
                "properties": {"pin": {"type": "string"}},
                "required": ["pin"]
            },
            secure=True
        )
        def verify_pin(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            pin = args.get("pin", "")
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            call_id = raw_data.get("call_id", "unknown")

            customer_id = global_data.get("pending_customer")
            expected_hash = global_data.get("pending_pin_hash")
            attempts = global_data.get("pin_attempts", 0)

            if not customer_id:
                return SwaigFunctionResult("Please identify yourself first.")

            if verify_customer(pin, expected_hash):
                log_security_event("VERIFICATION_SUCCESS", {
                    "call_id": call_id,
                    "customer_id": customer_id
                })

                return (
                    SwaigFunctionResult(
                        f"Verified! Welcome {global_data['pending_name']}. "
                        "How can I help? Orders or technical support?"
                    )
                    .record_call(control_id="main", stereo=True, format="mp3")
                    .update_global_data({
                        "verified": True,
                        "customer_id": customer_id,
                        "customer_name": global_data["pending_name"]
                    })
                )

            attempts += 1
            if attempts >= self.MAX_ATTEMPTS:
                log_security_event("ACCOUNT_LOCKED", {"call_id": call_id})
                return (
                    SwaigFunctionResult("Too many attempts. Goodbye.")
                    .hangup()
                )

            return (
                SwaigFunctionResult(f"Incorrect. {self.MAX_ATTEMPTS - attempts} left.")
                .update_global_data({"pin_attempts": attempts})
            )

        @self.tool(description="Route to orders department")
        def route_orders(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            if not global_data.get("verified"):
                return SwaigFunctionResult("Please verify first.")

            record_transfer("gateway", "orders")
            return (
                SwaigFunctionResult("Connecting to orders.", post_process=True)
                .swml_transfer("/orders", "Goodbye!", final=True)
            )

        @self.tool(description="Route to support department")
        def route_support(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            if not global_data.get("verified"):
                return SwaigFunctionResult("Please verify first.")

            record_transfer("gateway", "support")
            return (
                SwaigFunctionResult("Connecting to support.", post_process=True)
                .swml_transfer("/support", "Goodbye!", final=True)
            )


if __name__ == "__main__":
    agent = GatewayAgent()
    agent.run()
