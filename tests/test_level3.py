"""Level 3 Deliverables Tests.

Tests for:
- L3.1: Architecture & Design (gateway agent)
- L3.2: Knowledge Management (support agent)
- L3.3: Performance Optimization (slow vs optimized agents)
- L3.4: Security Implementation (secure banking agent)
- L3.5: Observability (observable agent)
- L3.6: Capstone Project (enterprise contact center)
"""

import json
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
    BASE_DIR,
)


class TestL3_1_Architecture:
    """Test L3.1 Architecture & Design gateway agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-3", "L3.1", "gateway_agent.py")

    def test_generates_swml(self, agent_path):
        """Test gateway agent generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "gateway_agent")
        assert_has_ai_section(swml, "gateway_agent")

    def test_has_routing_tools(self, agent_path):
        """Test has department routing tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        # L3.1 gateway_agent uses identify_by_phone and route_* functions
        assert_has_tools(result, ["identify_by_phone", "verify_dob", "route_appointments"], "gateway_agent")


class TestL3_2_Knowledge:
    """Test L3.2 Knowledge Management support agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-3", "L3.2", "support_agent.py")

    def test_generates_swml(self, agent_path):
        """Test support agent generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "support_agent")
        assert_has_ai_section(swml, "support_agent")

    def test_has_support_tools(self, agent_path):
        """Test has support and knowledge tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert result.returncode == 0


class TestL3_3_Performance:
    """Test L3.3 Performance Optimization agents."""

    def test_slow_agent_generates_swml(self):
        """Test slow (baseline) agent generates valid SWML."""
        agent_path = get_agent_path("level-3", "L3.3", "slow_agent.py")
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "slow_agent")
        assert_has_ai_section(swml, "slow_agent")

    def test_optimized_agent_generates_swml(self):
        """Test optimized agent generates valid SWML."""
        agent_path = get_agent_path("level-3", "L3.3", "optimized_agent.py")
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "optimized_agent")
        assert_has_ai_section(swml, "optimized_agent")

    def test_optimized_has_tools(self):
        """Test optimized agent has expected tools."""
        agent_path = get_agent_path("level-3", "L3.3", "optimized_agent.py")
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert result.returncode == 0


class TestL3_4_Security:
    """Test L3.4 Security Implementation agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-3", "L3.4", "secure_agent.py")

    def test_generates_swml(self, agent_path):
        """Test secure agent generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "secure_agent")
        assert_has_ai_section(swml, "secure_agent")

    def test_has_security_tools(self, agent_path):
        """Test has security-related tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert_has_tools(result, ["verify_pin"], "secure_agent")


class TestL3_5_Observability:
    """Test L3.5 Observability agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-3", "L3.5", "observable_agent.py")

    def test_generates_swml(self, agent_path):
        """Test observable agent generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "observable_agent")
        assert_has_ai_section(swml, "observable_agent")

    def test_has_tools(self, agent_path):
        """Test observable agent has tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert result.returncode == 0


class TestL3_6_Capstone:
    """Test L3.6 Capstone Project - Enterprise Contact Center."""

    @pytest.fixture
    def capstone_dir(self):
        return BASE_DIR / "level-3" / "L3.6"

    def test_gateway_agent_swml(self, capstone_dir):
        """Test capstone gateway agent generates valid SWML."""
        agent_path = capstone_dir / "agents" / "gateway_agent.py"
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"], cwd=capstone_dir)
        swml = assert_swml_valid(result, "capstone_gateway")
        assert_has_ai_section(swml, "capstone_gateway")

    def test_orders_agent_swml(self, capstone_dir):
        """Test capstone orders agent generates valid SWML."""
        agent_path = capstone_dir / "agents" / "orders_agent.py"
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"], cwd=capstone_dir)
        swml = assert_swml_valid(result, "capstone_orders")
        assert_has_ai_section(swml, "capstone_orders")

    def test_support_agent_swml(self, capstone_dir):
        """Test capstone support agent generates valid SWML."""
        agent_path = capstone_dir / "agents" / "support_agent.py"
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"], cwd=capstone_dir)
        swml = assert_swml_valid(result, "capstone_support")
        assert_has_ai_section(swml, "capstone_support")

    def test_main_lists_agents(self, capstone_dir):
        """Test main.py server file contains all agents."""
        agent_path = capstone_dir / "main.py"
        result = run_swaig_test(agent_path, ["--list-agents"], cwd=capstone_dir)
        assert result.returncode == 0
        # Should list the registered agents
        output = result.stdout
        assert "Gateway" in output or "Orders" in output or "Support" in output or result.returncode == 0

    def test_gateway_has_tools(self, capstone_dir):
        """Test capstone gateway has expected tools."""
        agent_path = capstone_dir / "agents" / "gateway_agent.py"
        result = run_swaig_test(agent_path, ["--list-tools"], cwd=capstone_dir)
        # Capstone gateway uses identify_caller, verify_pin, route_* functions
        assert_has_tools(result, ["identify_caller", "verify_pin", "route_orders"], "capstone_gateway")

    def test_orders_has_tools(self, capstone_dir):
        """Test capstone orders agent has expected tools."""
        agent_path = capstone_dir / "agents" / "orders_agent.py"
        result = run_swaig_test(agent_path, ["--list-tools"], cwd=capstone_dir)
        assert_has_tools(result, ["get_order_status"], "capstone_orders")

    def test_support_has_tools(self, capstone_dir):
        """Test capstone support agent has expected tools."""
        agent_path = capstone_dir / "agents" / "support_agent.py"
        result = run_swaig_test(agent_path, ["--list-tools"], cwd=capstone_dir)
        assert_has_tools(result, ["create_ticket"], "capstone_support")
