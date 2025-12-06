#!/usr/bin/env python3
"""Support agent for enterprise contact center.

Capstone Deliverable: Handles technical support, troubleshooting, and tickets.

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
from shared.metrics import record_function_call, record_ticket

logger = get_logger("support")


class SupportAgent(AgentBase):
    """Agent for technical support."""

    def __init__(self):
        super().__init__(name="support-agent", route="/support")

        self._configure_prompts()
        self.add_language("English", "en-US", "rime.spore")
        self._setup_functions()

        logger.info("Support agent initialized")

    def _configure_prompts(self):
        self.prompt_add_section(
            "Role",
            "Technical support specialist. Help with troubleshooting and issues."
        )

        self.prompt_add_section(
            "Troubleshooting Guide",
            bullets=[
                "Login issues: Reset password, clear cookies",
                "Performance: Clear cache, check requirements",
                "Connection: Check internet, restart app",
                "Billing: Transfer to billing department"
            ]
        )

        self.prompt_add_section(
            "Guidelines",
            bullets=[
                "Try troubleshooting first",
                "Create ticket if unresolved",
                "Escalate for complex issues"
            ]
        )

    def _setup_functions(self):
        @self.tool(
            description="Troubleshoot an issue",
            parameters={
                "type": "object",
                "properties": {
                    "issue": {"type": "string", "description": "Issue description"}
                },
                "required": ["issue"]
            },
            fillers=["Let me look into that..."]
        )
        def troubleshoot(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            issue = args.get("issue", "")
            issue_lower = issue.lower()

            # Pattern matching for common issues
            if any(w in issue_lower for w in ["login", "password", "sign in"]):
                return SwaigFunctionResult(
                    "For login issues: 1) Check your email spelling, "
                    "2) Try password reset, 3) Clear browser cookies, "
                    "4) Try incognito mode. Did any of these help?"
                )

            if any(w in issue_lower for w in ["slow", "performance", "lag"]):
                return SwaigFunctionResult(
                    "For performance: 1) Clear app cache, "
                    "2) Close other applications, 3) Restart the app, "
                    "4) Check you meet system requirements. Better?"
                )

            if any(w in issue_lower for w in ["connect", "network", "offline"]):
                return SwaigFunctionResult(
                    "For connection issues: 1) Check your internet, "
                    "2) Restart your router, 3) Disable VPN if using one, "
                    "4) Try mobile data. Does it connect now?"
                )

            if any(w in issue_lower for w in ["crash", "freeze", "stuck"]):
                return SwaigFunctionResult(
                    "For crashes: 1) Force close and restart, "
                    "2) Update to latest version, 3) Reinstall if needed, "
                    "4) Check for system updates. Want me to create a ticket?"
                )

            return SwaigFunctionResult(
                "I'll need more details to troubleshoot. "
                "Could you describe what's happening step by step? "
                "Or I can create a support ticket for our team."
            )

        @self.tool(
            description="Create support ticket",
            parameters={
                "type": "object",
                "properties": {
                    "issue": {"type": "string"},
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"]
                    }
                },
                "required": ["issue"]
            }
        )
        def create_ticket(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            issue = args.get("issue", "")
            priority = args.get("priority", "medium")
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            customer_name = global_data.get("customer_name", "Customer")

            ticket_id = f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S')}"

            # Record metric
            record_ticket("support", priority)

            logger.info(f"Ticket created: {ticket_id}, priority: {priority}")

            response_time = {
                "low": "48 hours",
                "medium": "24 hours",
                "high": "4 hours"
            }

            return (
                SwaigFunctionResult(
                    f"Created ticket {ticket_id} for you, {customer_name}. "
                    f"Priority: {priority}. "
                    f"We'll respond within {response_time[priority]}."
                )
                .update_global_data({
                    "ticket_id": ticket_id,
                    "ticket_issue": issue,
                    "ticket_priority": priority
                })
            )

        @self.tool(
            description="Add note to existing ticket",
            parameters={
                "type": "object",
                "properties": {
                    "note": {"type": "string"}
                },
                "required": ["note"]
            }
        )
        def add_ticket_note(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            note = args.get("note", "")
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            ticket_id = global_data.get("ticket_id")

            if not ticket_id:
                return SwaigFunctionResult(
                    "No active ticket. Want me to create one?"
                )

            notes = global_data.get("ticket_notes", [])
            notes.append({
                "time": datetime.now().isoformat(),
                "content": note
            })

            return (
                SwaigFunctionResult(f"Note added to {ticket_id}.")
                .update_global_data({"ticket_notes": notes})
            )

        @self.tool(description="Escalate to specialist")
        def escalate(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            raw_data = raw_data or {}
            global_data = raw_data.get("global_data", {})
            ticket_id = global_data.get("ticket_id")

            return (
                SwaigFunctionResult(
                    "Connecting you to a senior specialist. Please hold.",
                    post_process=True
                )
                .update_global_data({
                    "escalated": True,
                    "escalation_time": datetime.now().isoformat()
                })
                .swml_transfer("/specialist", "Goodbye!", final=True)
            )

        @self.tool(description="Get system status")
        def system_status(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
            return SwaigFunctionResult(
                "All systems operational. No known outages. "
                "If you're having issues, let's troubleshoot."
            )


if __name__ == "__main__":
    agent = SupportAgent()
    agent.run()
