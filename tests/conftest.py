"""Pytest configuration and fixtures for courseware deliverables tests.

Uses swaig-test CLI to validate agents produce expected SWML output
and function execution results.
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

import pytest


# Base path for deliverables
BASE_DIR = Path(__file__).parent.parent


def get_agent_path(level: str, lab: str, filename: str) -> Path:
    """Get full path to an agent file."""
    return BASE_DIR / level / lab / filename


def run_swaig_test(
    agent_path: Path,
    args: List[str],
    env: Optional[dict] = None,
    cwd: Optional[Path] = None
) -> subprocess.CompletedProcess:
    """Run swaig-test CLI command and return result.

    Args:
        agent_path: Path to the agent Python file
        args: Additional arguments to pass to swaig-test
        env: Optional environment variables
        cwd: Working directory for the command

    Returns:
        CompletedProcess with stdout, stderr, and returncode
    """
    # Use swaig-test from the venv
    swaig_test = BASE_DIR / "venv" / "bin" / "swaig-test"
    cmd = [str(swaig_test), str(agent_path)] + args

    # Merge environment
    run_env = os.environ.copy()
    if env:
        run_env.update(env)

    # Set default auth env vars that many agents expect
    run_env.setdefault("SWML_BASIC_AUTH_USER", "test")
    run_env.setdefault("SWML_BASIC_AUTH_PASSWORD", "test")

    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env=run_env,
        cwd=cwd or agent_path.parent
    )


def assert_swml_valid(result: subprocess.CompletedProcess, agent_name: str = "agent"):
    """Assert that SWML output is valid JSON with required structure."""
    assert result.returncode == 0, f"{agent_name} failed: {result.stderr}"

    try:
        swml = json.loads(result.stdout)
    except json.JSONDecodeError as e:
        pytest.fail(f"{agent_name} produced invalid JSON: {e}\nOutput: {result.stdout[:500]}")

    assert "sections" in swml, f"{agent_name} SWML missing 'sections'"
    assert "main" in swml["sections"], f"{agent_name} SWML missing 'sections.main'"

    return swml


def assert_has_ai_section(swml: dict, agent_name: str = "agent"):
    """Assert SWML has an AI section configured."""
    main = swml["sections"]["main"]
    ai_found = False
    for item in main:
        if "ai" in item:
            ai_found = True
            break
    assert ai_found, f"{agent_name} SWML missing AI section"


def assert_has_tools(result: subprocess.CompletedProcess, expected_tools: List[str], agent_name: str = "agent"):
    """Assert that agent has the expected tools."""
    assert result.returncode == 0, f"{agent_name} --list-tools failed: {result.stderr}"

    for tool in expected_tools:
        assert tool in result.stdout, f"{agent_name} missing tool: {tool}"


def assert_function_response(
    result: subprocess.CompletedProcess,
    expected_substrings: List[str],
    func_name: str = "function"
):
    """Assert function execution contains expected substrings."""
    assert result.returncode == 0, f"{func_name} execution failed: {result.stderr}"

    output = result.stdout.lower()
    for substring in expected_substrings:
        assert substring.lower() in output, \
            f"{func_name} response missing '{substring}'\nGot: {result.stdout[:500]}"


@pytest.fixture
def level1_path():
    """Path to level-1 deliverables."""
    return BASE_DIR / "level-1"


@pytest.fixture
def level2_path():
    """Path to level-2 deliverables."""
    return BASE_DIR / "level-2"


@pytest.fixture
def level3_path():
    """Path to level-3 deliverables."""
    return BASE_DIR / "level-3"
