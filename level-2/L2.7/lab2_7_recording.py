#!/usr/bin/env python3
"""Payment agent with call recording and PCI compliance.

Lab 2.7 Deliverable: Demonstrates call recording configuration,
consent flow, and pause/resume for sensitive data collection.
"""

from signalwire_agents import AgentBase, SwaigFunctionResult


class PaymentAgent(AgentBase):
    """Payment processing agent with recording controls."""

    def __init__(self):
        super().__init__(
            name="payment-agent",
            record_call=True,
            record_format="mp3",
            record_stereo=True  # Separate caller/agent channels
        )

        self.prompt_add_section(
            "Role",
            "You process payments for customers. "
            "Always disclose recording and pause for card details."
        )

        self.prompt_add_section(
            "Recording Policy",
            bullets=[
                "Disclose recording at call start",
                "Pause recording before collecting card number",
                "Resume recording after payment processed",
                "Never read back full card numbers"
            ]
        )

        self.add_language("English", "en-US", "rime.spore")

        self._setup_functions()

    def _setup_functions(self):
        """Define payment and recording control functions."""

        @self.tool(
            description="Get recording consent from caller",
            parameters={
                "type": "object",
                "properties": {
                    "consent_given": {
                        "type": "string",
                        "enum": ["yes", "no"],
                        "description": "Whether caller consents to recording"
                    }
                },
                "required": ["consent_given"]
            }
        )
        def handle_consent(consent_given: str) -> SwaigFunctionResult:
            if consent_given == "yes":
                return (
                    SwaigFunctionResult(
                        "Thank you for your consent. How can I help you today?"
                    )
                    .update_global_data({"recording_consent": True})
                    .record_call(control_id="main", stereo=True, format="mp3")
                )
            else:
                return (
                    SwaigFunctionResult(
                        "No problem, this call will not be recorded. "
                        "How can I help you today?"
                    )
                    .update_global_data({"recording_consent": False})
                )

        @self.tool(description="Prepare to collect payment card")
        def start_payment_collection() -> SwaigFunctionResult:
            return (
                SwaigFunctionResult(
                    "I'm pausing the recording for your security. "
                    "Please provide your card number."
                )
                .stop_record_call(control_id="main")
                .update_global_data({"payment_in_progress": True})
            )

        @self.tool(
            description="Process the payment card",
            parameters={
                "type": "object",
                "properties": {
                    "card_number": {
                        "type": "string",
                        "description": "16-digit card number"
                    },
                    "expiry": {
                        "type": "string",
                        "description": "Expiry date MM/YY"
                    },
                    "cvv": {
                        "type": "string",
                        "description": "3 or 4 digit CVV"
                    }
                },
                "required": ["card_number", "expiry", "cvv"]
            },
            secure=True  # Mark as secure function
        )
        def process_payment(
            card_number: str,
            expiry: str,
            cvv: str
        ) -> SwaigFunctionResult:
            # NEVER log full card details
            last_four = card_number[-4:] if len(card_number) >= 4 else "****"

            # Simulated payment processing
            # In production, integrate with payment processor

            return (
                SwaigFunctionResult(
                    f"Payment processed for card ending in {last_four}. "
                    "Recording has resumed. Is there anything else?"
                )
                .record_call(control_id="main", stereo=True, format="mp3")
                .update_global_data({
                    "payment_in_progress": False,
                    "payment_processed": True,
                    "card_last_four": last_four
                })
            )

        @self.tool(description="Cancel payment collection")
        def cancel_payment() -> SwaigFunctionResult:
            return (
                SwaigFunctionResult(
                    "Payment cancelled. Recording has resumed. "
                    "How else can I help you?"
                )
                .record_call(control_id="main", stereo=True, format="mp3")
                .update_global_data({"payment_in_progress": False})
            )

        @self.tool(
            description="Process a specific payment amount",
            parameters={
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "Payment amount in dollars"
                    },
                    "description": {
                        "type": "string",
                        "description": "What the payment is for"
                    }
                },
                "required": ["amount"]
            }
        )
        def initiate_payment(
            amount: float,
            description: str = "Payment"
        ) -> SwaigFunctionResult:
            return (
                SwaigFunctionResult(
                    f"To process a payment of ${amount:.2f} for {description}, "
                    "I'll need your card details. Recording will be paused."
                )
                .update_global_data({
                    "pending_amount": amount,
                    "payment_description": description
                })
            )


if __name__ == "__main__":
    agent = PaymentAgent()
    agent.run()
