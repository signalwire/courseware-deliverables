#!/usr/bin/env python3
"""Appointment agent with action chaining.

Lab 2.1 Deliverable: Demonstrates SwaigFunctionResult action chaining
including post-process actions for transfers and callbacks.
"""

from signalwire_agents import AgentBase, SwaigFunctionResult


class AppointmentAgent(AgentBase):
    """Agent for scheduling appointments with action chaining."""

    def __init__(self):
        super().__init__(name="appointment-agent")

        self.prompt_add_section(
            "Role",
            "You help customers schedule and confirm appointments."
        )

        self.prompt_add_section(
            "Capabilities",
            bullets=[
                "Confirm appointments with SMS notifications",
                "Schedule callbacks for follow-up",
                "Escalate to supervisor when needed"
            ]
        )

        self.add_language("English", "en-US", "rime.spore")
        self._setup_functions()

    def _setup_functions(self):
        @self.tool(
            description="Confirm an appointment",
            parameters={
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "Appointment date"},
                    "time": {"type": "string", "description": "Appointment time"},
                    "phone": {"type": "string", "description": "Customer phone"}
                },
                "required": ["date", "time", "phone"]
            }
        )
        def confirm_appointment(
            date: str,
            time: str,
            phone: str
        ) -> SwaigFunctionResult:
            """Confirm appointment with multiple chained actions."""
            return (
                SwaigFunctionResult(
                    f"Your appointment is confirmed for {date} at {time}. "
                    "I've sent a confirmation to your phone."
                )
                .add_action("send_sms", {
                    "to_number": phone,
                    "message": f"Appointment confirmed: {date} at {time}"
                })
                .add_action("set_meta_data", {
                    "appointment_date": date,
                    "appointment_time": time,
                    "confirmed": True
                })
            )

        @self.tool(
            description="Schedule a callback for the customer",
            parameters={
                "type": "object",
                "properties": {
                    "phone": {"type": "string"},
                    "reason": {"type": "string"}
                },
                "required": ["phone", "reason"]
            }
        )
        def schedule_callback(
            phone: str,
            reason: str
        ) -> SwaigFunctionResult:
            """Schedule callback using post-process action."""
            return (
                SwaigFunctionResult(
                    "I've scheduled a callback for you. "
                    "One of our team members will reach out soon."
                )
                .add_action("set_meta_data", {
                    "callback_phone": phone,
                    "callback_reason": reason,
                    "callback_scheduled": True
                }, post_process=True)
            )

        @self.tool(
            description="Escalate call to supervisor",
            parameters={
                "type": "object",
                "properties": {
                    "reason": {"type": "string", "description": "Escalation reason"}
                },
                "required": ["reason"]
            }
        )
        def escalate_call(reason: str) -> SwaigFunctionResult:
            """Escalate to supervisor with post-process transfer."""
            return (
                SwaigFunctionResult(
                    "I understand this needs supervisor attention. "
                    "Let me transfer you now."
                )
                .add_action("set_meta_data", {"escalation_reason": reason})
                .add_action("transfer", {
                    "dest": "+15551234567"
                }, post_process=True)
            )

        @self.tool(
            description="Cancel an appointment",
            parameters={
                "type": "object",
                "properties": {
                    "appointment_id": {"type": "string"},
                    "phone": {"type": "string"}
                },
                "required": ["appointment_id", "phone"]
            }
        )
        def cancel_appointment(
            appointment_id: str,
            phone: str
        ) -> SwaigFunctionResult:
            """Cancel appointment with SMS confirmation."""
            return (
                SwaigFunctionResult(
                    f"Appointment {appointment_id} has been cancelled. "
                    "I've sent a confirmation to your phone. "
                    "Would you like to reschedule?"
                )
                .add_action("send_sms", {
                    "to_number": phone,
                    "message": f"Appointment {appointment_id} cancelled."
                })
                .add_action("set_meta_data", {
                    "cancelled_appointment": appointment_id,
                    "cancellation_confirmed": True
                })
            )


if __name__ == "__main__":
    agent = AppointmentAgent()
    agent.run()
