# SignalWire AI Agents Certification - Deliverables Testing Guide

This document provides comprehensive instructions for manually testing all courseware deliverables.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Testing Tools](#testing-tools)
3. [Level 1 Tests](#level-1-tests)
4. [Level 2 Tests](#level-2-tests)
5. [Level 3 Tests](#level-3-tests)
6. [Capstone (L3.6) Tests](#capstone-l36-tests)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### 1. Python Environment

```bash
# Create and activate virtual environment
cd ~/workdir-backup/courseware-deliverables
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install signalwire-agents>=1.0.11 python-dotenv pytest
```

### 2. Environment Variables (Optional)

For production testing, set these environment variables:

```bash
export SWML_BASIC_AUTH_USER=your-username
export SWML_BASIC_AUTH_PASSWORD=your-password
export SIGNALWIRE_SPACE_NAME=your-space
export SIGNALWIRE_PROJECT_ID=your-project-id
export SIGNALWIRE_TOKEN=your-token
```

---

## Testing Tools

### swaig-test CLI

The primary testing tool is `swaig-test`, included with the SignalWire Agents SDK.

**Basic Usage:**

```bash
swaig-test <path-to-agent.py>
```

**With specific agent class:**

```bash
swaig-test <path-to-agent.py> --agent-class <ClassName>
```

**What swaig-test validates:**

- Agent instantiation (no errors on creation)
- SWAIG function registration
- Function parameter definitions
- SWML generation capability

### Expected Output Format

A successful test shows:

```text
Available SWAIG functions:
  function_name - Description (LOCAL webhook)
    Parameters:
      param_name (type) (required): Description
```

### Running the Agent Server

To test with live calls:

```bash
python <path-to-agent.py>
```

This starts the agent on `http://localhost:3000` (default).

---

## Level 1 Tests

### L1.2 - Hello World Agent

**Files:**

- `level-1/L1.2/hello_agent.py` - Functional pattern
- `level-1/L1.2/hello_class_agent.py` - Class-based pattern

**Test Commands:**

```bash
swaig-test level-1/L1.2/hello_agent.py
swaig-test level-1/L1.2/hello_class_agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  No SWAIG functions registered
```

**Manual Verification:**

- [x] Agent instantiates without errors
- [x] No SWAIG functions (basic hello world)
- [x] Run `python level-1/L1.2/hello_agent.py` - server starts on port 3000

**What to Check:**

- Agent has a name configured
- Prompt sections are defined
- Language/voice is configured (en-US, rime.spore)

---

### L1.4 - Production-Ready Agent

**File:** `level-1/L1.4/live_agent.py`

**Test Command:**

```bash
swaig-test level-1/L1.4/live_agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  No SWAIG functions registered
```

**Manual Verification:**

- [x] Agent instantiates without errors
- [x] Check docstring documents `SWML_BASIC_AUTH_USER` and `SWML_BASIC_AUTH_PASSWORD`
- [x] Prompt has Role and Guidelines sections
- [x] Route is set to `/agent`

---

### L1.7 - SWAIG Functions Agent

**File:** `level-1/L1.7/order_agent.py`

**Test Command:**

```bash
swaig-test level-1/L1.7/order_agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  get_order_status - Look up an order by order number (LOCAL webhook)
    Parameters: None
  find_orders_by_email - Find orders for a customer by email (LOCAL webhook)
    Parameters: None
  cancel_order - Cancel an order if it hasn't shipped yet (LOCAL webhook)
    Parameters: None
```

**Manual Verification:**

- [x] Three SWAIG functions registered
- [x] Functions have `fillers` for long operations
- [x] Mock data exists (ORDERS, CUSTOMERS dicts)
- [x] Functions return `SwaigFunctionResult`

**Function Test (Interactive):**

```bash
# Start the agent
python level-1/L1.7/order_agent.py

# In another terminal, test function call:
curl -X POST http://localhost:3000/swaig \
  -H "Content-Type: application/json" \
  -d '{"function":"get_order_status","argument":{"parsed":[{"order_number":"12345"}]}}'
```

---

## Level 2 Tests

### L2.1 - Action Chaining

**File:** `level-2/L2.1/lab2_1_actions.py`

**Test Command:**

```bash
swaig-test level-2/L2.1/lab2_1_actions.py
```

**Expected Output:**

```text
Available SWAIG functions:
  confirm_appointment - Confirm an appointment (LOCAL webhook)
  reschedule_appointment - Reschedule appointment (LOCAL webhook)
  cancel_appointment - Cancel appointment (LOCAL webhook)
```

**Manual Verification:**

- [x] Functions use `.add_action()` for chaining
- [x] Actions include: `set_meta_data`, `say`, `toggle_record`
- [x] `post_process=True` used where appropriate

---

### L2.2 - DataMap Integration

**File:** `level-2/L2.2/lab2_2_datamap.py`

**Test Command:**

```bash
swaig-test level-2/L2.2/lab2_2_datamap.py
```

**Expected Output:**

```text
Available SWAIG functions:
  get_user - Look up user information by ID
    Parameters:
      user_id (string) (required): The user ID (1-10)
  create_post - Create a new blog post
    Parameters:
      title (string) (required): Post title
      body (string) (required): Post content
  get_post - Get a blog post by ID
    Parameters:
      post_id (string) (required): The post ID
  get_user_posts - Get all posts by a specific user
    Parameters:
      user_id (string) (required): The user ID
```

**Manual Verification:**

- [x] Four DataMap functions registered
- [x] Uses `DataMap` class with fluent API
- [x] GET and POST webhooks configured
- [x] `output()` and `fallback_output()` defined
- [x] External API: jsonplaceholder.typicode.com

---

### L2.3 - Built-in Skills

**File:** `level-2/L2.3/lab2_3_skills.py`

**Test Command:**

```bash
swaig-test level-2/L2.3/lab2_3_skills.py --agent-class SkillsAgent
```

**Expected Output:**

```text
Available SWAIG functions:
  get_current_time - Get the current time... (LOCAL webhook)
  get_current_date - Get the current date (LOCAL webhook)
  calculate - Perform a mathematical calculation... (LOCAL webhook)
```

**Manual Verification:**

- [x] `datetime` skill added with timezone config
- [x] `math` skill added
- [x] Skills auto-register their functions
- [x] `MultiTimezoneAgent` class demonstrates multiple skill instances

---

### L2.4 - Custom Skills

**Files:**

- `level-2/L2.4/weather_skill.py` - Custom SkillBase implementation
- `level-2/L2.4/lab2_4_agent.py` - Agent using the skill

**Test Command:**

```bash
swaig-test level-2/L2.4/lab2_4_agent.py --agent-class WeatherAgent
```

**Expected Output:**

```text
Available SWAIG functions:
  get_weather - Get current weather for a city (LOCAL webhook)
    Parameters:
      city (string): City name
  list_weather_cities - List cities with available weather data (LOCAL webhook)
    Parameters: None
  compare_weather - Compare weather between two cities (LOCAL webhook)
    Parameters:
      city1 (string): First city
      city2 (string): Second city
```

**Manual Verification:**

- [x] `WeatherSkill` extends `SkillBase`
- [x] Has `SKILL_NAME`, `SKILL_DESCRIPTION`, `SKILL_VERSION`
- [x] Implements `setup()` returning bool
- [x] Implements `register_tools()` with `define_tool()`
- [x] Implements `get_parameter_schema()` classmethod
- [x] Agent uses `register_skill()` then `add_skill()` by name

---

### L2.5 - Context Workflows

**File:** `level-2/L2.5/lab2_5_contexts.py`

**Test Command:**

```bash
swaig-test level-2/L2.5/lab2_5_contexts.py
```

**Expected Output:**

```text
Available SWAIG functions:
  get_menu - Get the pizza menu (LOCAL webhook)
  start_order - Start a new pizza order (LOCAL webhook)
  add_pizza - Add a pizza to the order (LOCAL webhook)
  remove_last_item - Remove the last item... (LOCAL webhook)
  finish_order - Finish ordering... (LOCAL webhook)
  confirm_order - Confirm and place the order (LOCAL webhook)
  cancel_order - Cancel the order (LOCAL webhook)
  add_more - Go back to add more items (LOCAL webhook)
```

**Manual Verification:**

- [x] Three contexts defined: `greeting`, `ordering`, `checkout`
- [x] Uses `define_contexts()` API
- [x] Steps have `set_text()`, `set_step_criteria()`, `set_functions()`
- [x] Functions use `context_switch` action
- [x] State passed via `set_meta_data` action

---

### L2.6 - State Management

**File:** `level-2/L2.6/lab2_6_state.py`

**Test Command:**

```bash
swaig-test level-2/L2.6/lab2_6_state.py
```

**Expected Output:**

```text
Available SWAIG functions:
  identify_customer - Identify customer by phone number (LOCAL webhook)
  get_account_summary - Get account summary (LOCAL webhook)
  update_preferences - Update customer preferences (LOCAL webhook)
```

**Manual Verification:**

- [x] Uses `update_global_data()` for shared state
- [x] Functions access `raw_data.get("global_data", {})`
- [x] State persists across function calls

---

### L2.7 - Call Recording

**File:** `level-2/L2.7/lab2_7_recording.py`

**Test Command:**

```bash
swaig-test level-2/L2.7/lab2_7_recording.py
```

**Expected Output:**

```text
Available SWAIG functions:
  handle_consent - Get recording consent from caller (LOCAL webhook)
  start_payment_collection - Prepare to collect payment card (LOCAL webhook)
  process_payment - Process the payment card (LOCAL webhook)
  cancel_payment - Cancel payment collection (LOCAL webhook)
  initiate_payment - Process a specific payment amount (LOCAL webhook)
```

**Manual Verification:**

- [x] Agent configured with `record_call=True`
- [x] Uses `toggle_record` action with `pause`/`resume`
- [x] Recording paused for sensitive data (card numbers)
- [x] PCI compliance pattern demonstrated

---

### L2.8 - Call Transfers

**File:** `level-2/L2.8/lab2_8_transfer.py`

**Test Command:**

```bash
swaig-test level-2/L2.8/lab2_8_transfer.py
```

**Expected Output:**

```text
Available SWAIG functions:
  list_departments - List all available departments (LOCAL webhook)
  check_availability - Check if a department is currently available (LOCAL webhook)
  transfer_to_department - Transfer to a department (LOCAL webhook)
  transfer_with_context - Transfer with caller context (LOCAL webhook)
  leave_voicemail - Leave a voicemail... (LOCAL webhook)
```

**Manual Verification:**

- [x] Uses `transfer` action with `dest` parameter
- [x] `post_process=True` for transfers
- [x] Context passed via metadata before transfer
- [x] Handles unavailable departments gracefully

---

### L2.9 - Multi-Agent Architecture

**File:** `level-2/L2.9/lab2_9_multi_agent.py`

**Test Commands:**

```bash
swaig-test level-2/L2.9/lab2_9_multi_agent.py --agent-class GeneralAgent
swaig-test level-2/L2.9/lab2_9_multi_agent.py --agent-class SalesAgent
swaig-test level-2/L2.9/lab2_9_multi_agent.py --agent-class SupportAgent
```

**Manual Verification:**

- [x] Three agent classes defined
- [x] Each has unique `route` parameter
- [x] Uses `AgentServer` to register multiple agents
- [x] Agents can transfer between each other

---

### L2.10 - Docker Deployment

**Files:**

- `level-2/L2.10/agent.py`
- `level-2/L2.10/Dockerfile`
- `level-2/L2.10/docker-compose.yml`
- `level-2/L2.10/.env.example`

**Test Command:**

```bash
swaig-test level-2/L2.10/agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  get_status - Get system status (LOCAL webhook)
  get_time - Get current time (LOCAL webhook)
  get_help - Get help or support information (LOCAL webhook)
```

**Docker Verification:**

```bash
cd level-2/L2.10
docker build -t l2-10-agent .
docker run -p 3000:3000 l2-10-agent
# Test: curl http://localhost:3000/health
```

**Manual Verification:**

- [x] Dockerfile uses Python base image
- [x] `docker-compose.yml` includes health checks
- [x] Environment variables documented
- [x] `/health` and `/ready` endpoints defined

---

### L2.11 - Serverless Deployment

**Files:**

- `level-2/L2.11/handler.py`
- `level-2/L2.11/serverless.yml`

**Test Command:**

```bash
swaig-test level-2/L2.11/handler.py
```

**Expected Output:**

```text
Available SWAIG functions:
  get_status - Get service status (LOCAL webhook)
  get_deployment_info - Get deployment info (LOCAL webhook)
  echo - Echo a message back (LOCAL webhook)
  get_help - Get help information (LOCAL webhook)
```

**Manual Verification:**

- [x] Agent class suitable for Lambda/serverless
- [x] `serverless.yml` defines function handler
- [x] Stateless design pattern

---

## Level 3 Tests

### L3.1 - Architecture & Design

**Files:**

- `level-3/L3.1/gateway_agent.py`
- `level-3/L3.1/adr/` (Architecture Decision Records)

**Test Command:**

```bash
swaig-test level-3/L3.1/gateway_agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  identify_by_phone - Identify patient by phone number (LOCAL webhook)
  verify_dob - Verify date of birth (LOCAL webhook)
  verify_ssn - Verify last 4 digits of SSN (LOCAL webhook)
  route_appointments - Route to appointments department (LOCAL webhook)
  route_billing - Route to billing department (LOCAL webhook)
  route_medical - Route to medical team (LOCAL webhook)
```

**Manual Verification:**

- [x] Clean separation of concerns (methods for each responsibility)
- [x] Security logging without sensitive data
- [x] Multi-factor verification flow
- [x] ADR documents explain design decisions

---

### L3.2 - Knowledge Management

**Files:**

- `level-3/L3.2/support_agent.py`
- `level-3/L3.2/docs/faq.md`
- `level-3/L3.2/docs/features.md`

**Test Command:**

```bash
swaig-test level-3/L3.2/support_agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  check_license - Check customer license status by license key
  check_version - Check if a software version is current
  installation_help - Get installation help (LOCAL webhook)
  troubleshoot - Troubleshoot a specific issue (LOCAL webhook)
  create_ticket - Create a support ticket (LOCAL webhook)
  report_feedback - Report incorrect or incomplete answer (LOCAL webhook)
  escalate_to_human - Escalate to human support (LOCAL webhook)
```

**Manual Verification:**

- [x] DataMap functions for external API calls
- [x] Local troubleshooting functions
- [x] Ticket creation with metadata
- [x] Escalation to human agents
- [x] Knowledge base documentation exists

---

### L3.3 - Performance Optimization

**Files:**

- `level-3/L3.3/slow_agent.py` - Unoptimized version
- `level-3/L3.3/optimized_agent.py` - Optimized version
- `level-3/L3.3/performance_baseline.md`

**Test Commands:**

```bash
swaig-test level-3/L3.3/slow_agent.py
swaig-test level-3/L3.3/optimized_agent.py
```

**Manual Verification:**

- [x] Both agents produce same functions
- [x] Optimized version uses caching
- [x] Optimized version uses async patterns
- [x] Performance document explains improvements

---

### L3.4 - Security Implementation

**File:** `level-3/L3.4/secure_agent.py`

**Test Command:**

```bash
swaig-test level-3/L3.4/secure_agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  start_verification - Start account verification (LOCAL webhook)
  verify_pin - Verify PIN (LOCAL webhook)
  get_balance - Get account balance (LOCAL webhook)
  initiate_payment - Initiate a payment (LOCAL webhook)
  process_card_payment - Process card payment (LOCAL webhook)
```

**Manual Verification:**

- [x] PIN verification with hash comparison
- [x] Account lockout after failed attempts
- [x] Recording pause for sensitive data
- [x] Security event logging
- [x] `secure=True` on sensitive functions
- [x] Input validation patterns

---

### L3.5 - Observability

**Files:**

- `level-3/L3.5/observable_agent.py`
- `level-3/L3.5/metrics.py`
- `level-3/L3.5/alerts.yml`
- `level-3/L3.5/dashboard.json`

**Test Command:**

```bash
swaig-test level-3/L3.5/observable_agent.py
```

**Expected Output:**

```text
Available SWAIG functions:
  get_order_status - Look up order status (LOCAL webhook)
  create_ticket - Create a support ticket (LOCAL webhook)
  transfer_specialist - Transfer to specialist (LOCAL webhook)
  system_status - Get system status (LOCAL webhook)
```

**Manual Verification:**

- [x] Structured JSON logging
- [x] Prometheus metrics integration
- [x] Function call timing
- [x] Alert definitions in `alerts.yml`
- [x] Dashboard configuration

---

## Capstone (L3.6) Tests

### Project Structure

```diagram
level-3/L3.6/
├── agents/
│   ├── gateway_agent.py
│   ├── orders_agent.py
│   └── support_agent.py
├── shared/
│   ├── auth.py
│   ├── logging_config.py
│   └── metrics.py
├── deployment/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .env.example
├── tests/
│   └── test_agents.py
├── main.py
└── requirements.txt
```

### Agent Tests

**Test Commands:**

```bash
swaig-test level-3/L3.6/agents/gateway_agent.py
swaig-test level-3/L3.6/agents/orders_agent.py
swaig-test level-3/L3.6/agents/support_agent.py
```

**Gateway Agent Expected:**

```text
Available SWAIG functions:
  identify_caller - Identify caller by phone (LOCAL webhook)
  verify_pin - Verify PIN (LOCAL webhook)
  route_orders - Route to orders department (LOCAL webhook)
  route_support - Route to support department (LOCAL webhook)
```

**Orders Agent Expected:**

```text
Available SWAIG functions:
  get_order_status - Get order status (LOCAL webhook)
  get_tracking - Get tracking information (LOCAL webhook)
  initiate_return - Start a return (LOCAL webhook)
  cancel_order - Cancel an order (LOCAL webhook)
  list_orders - List customer orders (LOCAL webhook)
```

**Support Agent Expected:**

```text
Available SWAIG functions:
  troubleshoot - Troubleshoot an issue (LOCAL webhook)
  create_ticket - Create support ticket (LOCAL webhook)
  add_ticket_note - Add note to existing ticket (LOCAL webhook)
  escalate - Escalate to specialist (LOCAL webhook)
  system_status - Get system status (LOCAL webhook)
```

### Unit Tests

```bash
cd level-3/L3.6
pytest tests/test_agents.py -v
```

**Expected Results:**

```text
tests/test_agents.py::TestAuthUtilities::test_hash_pin PASSED
tests/test_agents.py::TestAuthUtilities::test_verify_customer PASSED
tests/test_agents.py::TestAuthUtilities::test_mask_account PASSED
tests/test_agents.py::TestMetrics::test_record_functions_no_crash PASSED
tests/test_agents.py::TestLogging::test_get_logger PASSED
tests/test_agents.py::TestLogging::test_log_security_event PASSED
tests/test_agents.py::TestAgentInitialization::test_gateway_agent_init PASSED
tests/test_agents.py::TestAgentInitialization::test_orders_agent_init PASSED
tests/test_agents.py::TestAgentInitialization::test_support_agent_init PASSED
```

### Full Server Test

```bash
cd level-3/L3.6
python main.py
```

**Verify endpoints:**

```bash
# Health check
curl http://localhost:3000/health

# Readiness check
curl http://localhost:3000/ready

# Agent SWML (each agent)
curl http://localhost:3000/gateway
curl http://localhost:3000/orders
curl http://localhost:3000/support
```

### Docker Deployment Test

```bash
cd level-3/L3.6/deployment
cp .env.example .env
# Edit .env with your credentials
docker-compose up --build
```

---

## Troubleshooting

### Common Issues

**1. Module not found: signalwire_agents**

```bash
# Ensure venv is activated
source venv/bin/activate
pip install signalwire-agents
```

**2. Multiple service classes found**

```bash
# Specify the class explicitly
swaig-test file.py --agent-class ClassName
```

**3. Skill loading failed**

```bash
# Some skills require additional packages
pip install <required-package>
```

**4. Permission denied on Docker**

```bash
# Add user to docker group or use sudo
sudo docker-compose up
```

**5. Port already in use**

```bash
# Change port in environment or kill existing process
export PORT=3001
# or
lsof -ti:3000 | xargs kill
```

### Validation Checklist

For each deliverable, verify:

- [ ] `swaig-test` runs without errors
- [ ] Expected SWAIG functions are registered
- [ ] Function parameters match requirements
- [ ] Agent can be started with `python <file>.py`
- [ ] No hardcoded credentials in source code
- [ ] Environment variables documented in docstring
- [ ] Code follows SDK patterns (not deprecated APIs)

---

## Quick Test Script

Run all tests at once:

```bash
#!/bin/bash
source venv/bin/activate

echo "=== Testing All Deliverables ==="

# Level 1
for f in level-1/L1.*/**.py; do
    echo "Testing: $f"
    swaig-test "$f" 2>&1 | head -2
done

# Level 2
for f in level-2/L2.*/lab*.py level-2/L2.10/agent.py level-2/L2.11/handler.py; do
    echo "Testing: $f"
    swaig-test "$f" 2>&1 | head -2
done

# Level 3
for f in level-3/L3.*/**.py; do
    echo "Testing: $f"
    swaig-test "$f" 2>&1 | head -2
done

# Capstone
echo "Testing: L3.6 Capstone"
pytest level-3/L3.6/tests/test_agents.py -v

echo "=== All Tests Complete ==="
```

Save as `run_all_tests.sh` and execute:

```bash
chmod +x run_all_tests.sh
./run_all_tests.sh
```
