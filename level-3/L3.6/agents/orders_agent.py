#!/usr/bin/env python3
"""Orders agent for enterprise contact center.

Capstone Deliverable: Handles order status, returns, and shipping inquiries.

Environment variables:
    SWML_BASIC_AUTH_USER: Basic auth username (auto-detected by SDK)
    SWML_BASIC_AUTH_PASSWORD: Basic auth password (auto-detected by SDK)
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from signalwire_agents import AgentBase, SwaigFunctionResult
from shared.logging_config import get_logger
from shared.metrics import record_function_call

logger = get_logger("orders")


class OrdersAgent(AgentBase):
    """Agent for order management."""

    # Simulated orders database
    ORDERS = {
        "ORD-001": {
            "customer": "C001",
            "status": "shipped",
            "items": ["Widget Pro", "Gadget Plus"],
            "tracking": "1Z999AA10123456784",
            "carrier": "UPS"
        },
        "ORD-002": {
            "customer": "C001",
            "status": "processing",
            "items": ["Super Deluxe Kit"],
            "tracking": None,
            "carrier": None
        },
        "ORD-003": {
            "customer": "C002",
            "status": "delivered",
            "items": ["Basic Starter Pack"],
            "tracking": "9400111899223456789",
            "carrier": "USPS"
        }
    }

    def __init__(self):
        super().__init__(name="orders-agent", route="/orders")

        self._configure_prompts()
        self.add_language("English", "en-US", "rime.spore")
        self._setup_functions()

        logger.info("Orders agent initialized")

    def _configure_prompts(self):
        self.prompt_add_section(
            "Role",
            "Orders specialist. Help with order status, returns, and shipping."
        )

        self.prompt_add_section(
            "Capabilities",
            bullets=[
                "Look up order status by order ID",
                "Provide shipping and tracking info",
                "Process return requests",
                "Cancel orders not yet shipped"
            ]
        )

    def _setup_functions(self):
        @self.tool(
            description="Get order status",
            parameters={
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"]
            },
            fillers=["Looking up your order..."]
        )
        def get_order_status(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            order_id = args.get("order_id", "")
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            customer_id = global_data.get("customer_id")

            order = self.ORDERS.get(order_id)

            if not order:
                return SwaigFunctionResult(f"Order {order_id} not found.")

            # Security: only show orders belonging to verified customer
            if customer_id and order["customer"] != customer_id:
                return SwaigFunctionResult(
                    "That order doesn't belong to your account."
                )

            items = ", ".join(order["items"])
            status = order["status"]

            if status == "shipped":
                return SwaigFunctionResult(
                    f"Order {order_id}: Shipped via {order['carrier']}. "
                    f"Items: {items}. Want tracking details?"
                )
            elif status == "delivered":
                return SwaigFunctionResult(
                    f"Order {order_id}: Delivered. Items: {items}. "
                    "Need to start a return?"
                )
            else:
                return SwaigFunctionResult(
                    f"Order {order_id}: {status.title()}. Items: {items}."
                )

        @self.tool(
            description="Get tracking information",
            parameters={
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"]
            }
        )
        def get_tracking(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            order_id = args.get("order_id", "")
            order = self.ORDERS.get(order_id)

            if not order:
                return SwaigFunctionResult(f"Order {order_id} not found.")

            if not order["tracking"]:
                return SwaigFunctionResult(
                    f"Order {order_id} hasn't shipped yet. No tracking available."
                )

            return SwaigFunctionResult(
                f"Tracking number: {order['tracking']} via {order['carrier']}. "
                "Check the carrier website for delivery updates."
            )

        @self.tool(
            description="Start a return",
            parameters={
                "type": "object",
                "properties": {
                    "order_id": {"type": "string"},
                    "reason": {"type": "string"}
                },
                "required": ["order_id", "reason"]
            }
        )
        def initiate_return(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            order_id = args.get("order_id", "")
            reason = args.get("reason", "")
            order = self.ORDERS.get(order_id)

            if not order:
                return SwaigFunctionResult(f"Order {order_id} not found.")

            if order["status"] != "delivered":
                return SwaigFunctionResult(
                    "Returns can only be initiated for delivered orders."
                )

            return_id = f"RET-{datetime.now().strftime('%Y%m%d%H%M%S')}"

            return (
                SwaigFunctionResult(
                    f"Return {return_id} created for order {order_id}. "
                    "You'll receive a shipping label by email within 24 hours."
                )
                .update_global_data({
                    "return_id": return_id,
                    "return_order": order_id,
                    "return_reason": reason
                })
            )

        @self.tool(
            description="Cancel an order",
            parameters={
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"]
            }
        )
        def cancel_order(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            order_id = args.get("order_id", "")
            order = self.ORDERS.get(order_id)

            if not order:
                return SwaigFunctionResult(f"Order {order_id} not found.")

            if order["status"] in ["shipped", "delivered"]:
                return SwaigFunctionResult(
                    f"Order {order_id} has already {order['status']}. "
                    "Would you like to start a return instead?"
                )

            return SwaigFunctionResult(
                f"Order {order_id} has been cancelled. "
                "Refund will process in 3-5 business days."
            )

        @self.tool(description="List customer orders")
        def list_orders(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            customer_id = global_data.get("customer_id")

            if not customer_id:
                return SwaigFunctionResult(
                    "Please verify your identity first."
                )

            customer_orders = [
                f"{oid}: {o['status']}"
                for oid, o in self.ORDERS.items()
                if o["customer"] == customer_id
            ]

            if not customer_orders:
                return SwaigFunctionResult("No orders found for your account.")

            return SwaigFunctionResult(
                f"Your orders: {', '.join(customer_orders)}. "
                "Which one would you like details on?"
            )


if __name__ == "__main__":
    agent = OrdersAgent()
    agent.run()
