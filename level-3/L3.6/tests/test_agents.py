"""Tests for enterprise contact center agents.

Capstone Deliverable: Basic agent tests.
"""

import pytest
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestAuthUtilities:
    """Test authentication utilities."""

    def test_hash_pin(self):
        from shared.auth import hash_pin

        result = hash_pin("1234")
        assert len(result) == 64  # SHA-256 produces 64 hex chars
        assert result == hash_pin("1234")  # Deterministic
        assert result != hash_pin("5678")  # Different PINs differ

    def test_verify_customer(self):
        from shared.auth import hash_pin, verify_customer

        stored = hash_pin("1234")
        assert verify_customer("1234", stored) is True
        assert verify_customer("wrong", stored) is False

    def test_mask_account(self):
        from shared.auth import mask_account

        assert mask_account("ACC123456") == "*****3456"
        assert mask_account("1234") == "1234"
        assert mask_account("") == "****"


class TestMetrics:
    """Test metrics utilities."""

    def test_record_functions_no_crash(self):
        """Ensure metric functions don't crash without prometheus."""
        from shared.metrics import (
            record_function_call,
            record_ticket,
            record_transfer,
            record_error
        )

        # These should not raise even if prometheus is unavailable
        record_function_call("test", "test_func", True, 0.1)
        record_ticket("test", "medium")
        record_transfer("gateway", "orders")
        record_error("test", "test_error")


class TestLogging:
    """Test logging utilities."""

    def test_get_logger(self):
        from shared.logging_config import get_logger

        logger = get_logger("test")
        assert logger is not None
        assert logger.name == "test"

    def test_log_security_event(self):
        from shared.logging_config import log_security_event

        # Should not raise
        log_security_event("TEST_EVENT", {
            "call_id": "123",
            "pin": "secret"  # Should be filtered
        })


class TestAgentInitialization:
    """Test agent can be instantiated."""

    def test_gateway_agent_init(self):
        """Test gateway agent can be created."""
        # Set required env vars (auto-detected by SDK)
        os.environ["SWML_BASIC_AUTH_USER"] = "test"
        os.environ["SWML_BASIC_AUTH_PASSWORD"] = "test"

        from agents.gateway_agent import GatewayAgent
        agent = GatewayAgent()
        assert agent._name == "gateway-agent"

    def test_orders_agent_init(self):
        """Test orders agent can be created."""
        os.environ["SWML_BASIC_AUTH_USER"] = "test"
        os.environ["SWML_BASIC_AUTH_PASSWORD"] = "test"

        from agents.orders_agent import OrdersAgent
        agent = OrdersAgent()
        assert agent._name == "orders-agent"

    def test_support_agent_init(self):
        """Test support agent can be created."""
        os.environ["SWML_BASIC_AUTH_USER"] = "test"
        os.environ["SWML_BASIC_AUTH_PASSWORD"] = "test"

        from agents.support_agent import SupportAgent
        agent = SupportAgent()
        assert agent._name == "support-agent"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
