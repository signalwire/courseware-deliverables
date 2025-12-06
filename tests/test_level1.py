"""Level 1 Deliverables Tests.

Tests for:
- L1.2: Hello World agents (functional and class-based)
- L1.4: Live agent with production config
- L1.7: Order agent with SWAIG functions
"""

import pytest
import sys
from pathlib import Path

# Add tests directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from conftest import (
    get_agent_path,
    run_swaig_test,
    assert_swml_valid,
    assert_has_ai_section,
    assert_has_tools,
    assert_function_response,
)


class TestL1_2_HelloWorldAgent:
    """Test L1.2 Hello World agents."""

    def test_hello_agent_generates_swml(self):
        """Test functional hello_agent.py generates valid SWML."""
        agent_path = get_agent_path("level-1", "L1.2", "hello_agent.py")
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "hello_agent")
        assert_has_ai_section(swml, "hello_agent")

    def test_hello_class_agent_generates_swml(self):
        """Test class-based hello_class_agent.py generates valid SWML."""
        agent_path = get_agent_path("level-1", "L1.2", "hello_class_agent.py")
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "hello_class_agent")
        assert_has_ai_section(swml, "hello_class_agent")


class TestL1_4_LiveAgent:
    """Test L1.4 Live Agent with production config."""

    def test_live_agent_generates_swml(self):
        """Test live_agent.py generates valid SWML."""
        agent_path = get_agent_path("level-1", "L1.4", "live_agent.py")
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "live_agent")
        assert_has_ai_section(swml, "live_agent")


class TestL1_7_OrderAgent:
    """Test L1.7 Order Agent with SWAIG functions."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-1", "L1.7", "order_agent.py")

    def test_generates_swml(self, agent_path):
        """Test order_agent.py generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "order_agent")
        assert_has_ai_section(swml, "order_agent")

    def test_has_expected_tools(self, agent_path):
        """Test order_agent has all expected tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert_has_tools(
            result,
            ["get_order_status", "find_orders_by_email", "cancel_order"],
            "order_agent"
        )

    def test_get_order_status_found(self, agent_path):
        """Test get_order_status returns status for existing order."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "get_order_status", "--order_number", "12345"]
        )
        assert_function_response(result, ["shipped", "fedex"], "get_order_status")

    def test_get_order_status_not_found(self, agent_path):
        """Test get_order_status handles missing order."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "get_order_status", "--order_number", "99999"]
        )
        assert_function_response(result, ["not found"], "get_order_status")

    def test_find_orders_by_email_found(self, agent_path):
        """Test find_orders_by_email returns orders for known customer."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "find_orders_by_email", "--email", "john@example.com"]
        )
        assert_function_response(result, ["12345", "67890"], "find_orders_by_email")

    def test_find_orders_by_email_not_found(self, agent_path):
        """Test find_orders_by_email handles unknown customer."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "find_orders_by_email", "--email", "unknown@example.com"]
        )
        assert_function_response(result, ["no orders found"], "find_orders_by_email")

    def test_cancel_order_processing(self, agent_path):
        """Test cancel_order succeeds for processing orders."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "cancel_order", "--order_number", "67890"]
        )
        assert_function_response(result, ["cancelled"], "cancel_order")

    def test_cancel_order_shipped(self, agent_path):
        """Test cancel_order fails for shipped orders."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "cancel_order", "--order_number", "12345"]
        )
        assert_function_response(result, ["already shipped"], "cancel_order")

    def test_cancel_order_not_found(self, agent_path):
        """Test cancel_order handles missing order."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "cancel_order", "--order_number", "99999"]
        )
        assert_function_response(result, ["not found"], "cancel_order")
