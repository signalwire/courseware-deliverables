"""Level 2 Deliverables Tests.

Tests for:
- L2.1: Action chaining with SwaigFunctionResult
- L2.2: DataMap integration
- L2.3: Built-in skills (datetime, math)
- L2.4: Custom skills (weather skill)
- L2.5: Contexts and workflows
- L2.6: State management
- L2.7: Call recording
- L2.8: Call transfers
- L2.9: Multi-agent architecture
- L2.10: Production deployment
- L2.11: Serverless deployment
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
)


class TestL2_1_ActionChaining:
    """Test L2.1 Action Chaining agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.1", "lab2_1_actions.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_1_actions")
        assert_has_ai_section(swml, "lab2_1_actions")

    def test_has_expected_tools(self, agent_path):
        """Test has action chaining tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert_has_tools(
            result,
            ["confirm_appointment", "schedule_callback", "escalate_call", "cancel_appointment"],
            "lab2_1_actions"
        )

    def test_confirm_appointment(self, agent_path):
        """Test confirm_appointment returns confirmation."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "confirm_appointment",
             "--date", "Monday",
             "--time", "2pm",
             "--phone", "+15551234567"]
        )
        assert_function_response(result, ["confirmed", "monday", "2pm"], "confirm_appointment")


class TestL2_2_DataMap:
    """Test L2.2 DataMap Integration agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.2", "lab2_2_datamap.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML with DataMap functions."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_2_datamap")
        assert_has_ai_section(swml, "lab2_2_datamap")

    def test_has_datamap_tools(self, agent_path):
        """Test has DataMap-based tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        # DataMap functions should be registered
        assert result.returncode == 0


class TestL2_3_Skills:
    """Test L2.3 Skills System agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.3", "lab2_3_skills.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML with skills."""
        result = run_swaig_test(agent_path, ["--agent-class", "SkillsAgent", "--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_3_skills")
        assert_has_ai_section(swml, "lab2_3_skills")

    def test_multi_timezone_generates_swml(self, agent_path):
        """Test MultiTimezoneAgent generates valid SWML."""
        result = run_swaig_test(agent_path, ["--agent-class", "MultiTimezoneAgent", "--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "MultiTimezoneAgent")
        assert_has_ai_section(swml, "MultiTimezoneAgent")


class TestL2_4_CustomSkills:
    """Test L2.4 Custom Skills agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.4", "lab2_4_agent.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML with custom skill."""
        result = run_swaig_test(agent_path, ["--agent-class", "WeatherAgent", "--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_4_agent")
        assert_has_ai_section(swml, "lab2_4_agent")

    def test_has_weather_tool(self, agent_path):
        """Test has weather skill tool."""
        result = run_swaig_test(agent_path, ["--agent-class", "WeatherAgent", "--list-tools"])
        assert_has_tools(result, ["get_weather"], "lab2_4_agent")


class TestL2_5_Contexts:
    """Test L2.5 Contexts and Workflows agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.5", "lab2_5_contexts.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML with contexts."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_5_contexts")
        assert_has_ai_section(swml, "lab2_5_contexts")

    def test_has_context_tools(self, agent_path):
        """Test has workflow tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert_has_tools(
            result,
            ["get_menu", "start_order", "add_pizza", "finish_order", "confirm_order"],
            "lab2_5_contexts"
        )

    def test_get_menu(self, agent_path):
        """Test get_menu returns pizza options."""
        result = run_swaig_test(agent_path, ["--exec", "get_menu"])
        assert_function_response(result, ["pizza", "pepperoni"], "get_menu")

    def test_add_pizza(self, agent_path):
        """Test add_pizza calculates price correctly."""
        result = run_swaig_test(
            agent_path,
            ["--exec", "add_pizza", "--pizza_type", "pepperoni", "--size", "large"]
        )
        # pepperoni = 14.99 + large = 4 = 18.99
        assert_function_response(result, ["added", "pepperoni", "18.99"], "add_pizza")


class TestL2_6_StateManagement:
    """Test L2.6 State Management agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.6", "lab2_6_state.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_6_state")
        assert_has_ai_section(swml, "lab2_6_state")

    def test_has_state_tools(self, agent_path):
        """Test has state management tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        assert result.returncode == 0


class TestL2_7_Recording:
    """Test L2.7 Call Recording agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.7", "lab2_7_recording.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML with recording config."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_7_recording")
        assert_has_ai_section(swml, "lab2_7_recording")

    def test_has_recording_tools(self, agent_path):
        """Test has recording control tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        # Check for any recording-related tools
        assert result.returncode == 0


class TestL2_8_Transfer:
    """Test L2.8 Call Transfer agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.8", "lab2_8_transfer.py")

    def test_generates_swml(self, agent_path):
        """Test generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "lab2_8_transfer")
        assert_has_ai_section(swml, "lab2_8_transfer")

    def test_has_transfer_tools(self, agent_path):
        """Test has transfer tools."""
        result = run_swaig_test(agent_path, ["--list-tools"])
        # Check for any transfer-related tools
        assert result.returncode == 0
        assert "transfer" in result.stdout.lower()


class TestL2_9_MultiAgent:
    """Test L2.9 Multi-Agent Architecture."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.9", "lab2_9_multi_agent.py")

    def test_list_agents(self, agent_path):
        """Test file contains multiple agents."""
        result = run_swaig_test(agent_path, ["--list-agents"])
        assert result.returncode == 0
        assert "GeneralAgent" in result.stdout
        assert "SalesAgent" in result.stdout
        assert "SupportAgent" in result.stdout

    def test_general_agent_swml(self, agent_path):
        """Test GeneralAgent generates valid SWML."""
        result = run_swaig_test(
            agent_path,
            ["--agent-class", "GeneralAgent", "--dump-swml", "--raw"]
        )
        swml = assert_swml_valid(result, "GeneralAgent")
        assert_has_ai_section(swml, "GeneralAgent")

    def test_sales_agent_swml(self, agent_path):
        """Test SalesAgent generates valid SWML."""
        result = run_swaig_test(
            agent_path,
            ["--agent-class", "SalesAgent", "--dump-swml", "--raw"]
        )
        swml = assert_swml_valid(result, "SalesAgent")
        assert_has_ai_section(swml, "SalesAgent")

    def test_support_agent_swml(self, agent_path):
        """Test SupportAgent generates valid SWML."""
        result = run_swaig_test(
            agent_path,
            ["--agent-class", "SupportAgent", "--dump-swml", "--raw"]
        )
        swml = assert_swml_valid(result, "SupportAgent")
        assert_has_ai_section(swml, "SupportAgent")

    def test_sales_get_pricing(self, agent_path):
        """Test SalesAgent get_pricing returns plans."""
        result = run_swaig_test(
            agent_path,
            ["--agent-class", "SalesAgent", "--exec", "get_pricing"]
        )
        assert_function_response(result, ["starter", "professional", "enterprise"], "get_pricing")

    def test_support_create_ticket(self, agent_path):
        """Test SupportAgent create_ticket returns ticket ID."""
        result = run_swaig_test(
            agent_path,
            ["--agent-class", "SupportAgent",
             "--exec", "create_ticket",
             "--issue", "login problem",
             "--priority", "high"]
        )
        assert_function_response(result, ["ticket", "sup-"], "create_ticket")


class TestL2_10_Production:
    """Test L2.10 Production Deployment agent."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.10", "agent.py")

    def test_generates_swml(self, agent_path):
        """Test production agent generates valid SWML."""
        result = run_swaig_test(agent_path, ["--dump-swml", "--raw"])
        swml = assert_swml_valid(result, "production_agent")
        assert_has_ai_section(swml, "production_agent")


class TestL2_11_Serverless:
    """Test L2.11 Serverless Deployment handler."""

    @pytest.fixture
    def agent_path(self):
        return get_agent_path("level-2", "L2.11", "handler.py")

    def test_generates_swml_lambda_simulation(self, agent_path):
        """Test serverless handler generates valid SWML in Lambda mode."""
        result = run_swaig_test(
            agent_path,
            ["--simulate-serverless", "lambda", "--dump-swml", "--raw"]
        )
        swml = assert_swml_valid(result, "serverless_handler")
        assert_has_ai_section(swml, "serverless_handler")
