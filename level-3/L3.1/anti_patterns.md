# Voice Agent Anti-Patterns Analysis

This document identifies common anti-patterns in voice agent development and provides corrected approaches.

---

## Anti-Pattern 1: Monolithic Prompt

### Problem

```python
# BAD: Everything in one massive prompt
self.prompt_add_section(
    "Role",
    "You are an incredibly helpful, wonderfully friendly customer service "
    "representative who works for our amazing company and handles all "
    "customer inquiries including orders, returns, billing, technical "
    "support, account management, and general questions. You should always "
    "be polite and professional and patient and thorough and helpful and "
    "make sure to greet customers and thank them and ask if there's "
    "anything else and speak clearly and at a moderate pace..."
)
```

### Issues

- Verbose, unfocused instructions
- Higher latency and cost
- Agent confusion about priorities

### Correction

```python
# GOOD: Concise, structured prompt
self.prompt_add_section("Role", "Customer service agent for TechCorp.")

self.prompt_add_section(
    "Guidelines",
    bullets=[
        "Be helpful and concise",
        "Confirm before taking actions",
        "Offer alternatives when needed"
    ]
)
```

---

## Anti-Pattern 2: Sequential External Calls

### Problem

```python
# BAD: Sequential API calls block the response
def check_inventory(sku: str):
    warehouse_a = requests.get(f"{API}/warehouse/a/{sku}").json()  # 500ms
    warehouse_b = requests.get(f"{API}/warehouse/b/{sku}").json()  # 500ms
    warehouse_c = requests.get(f"{API}/warehouse/c/{sku}").json()  # 500ms
    # Total: 1500ms minimum!
    return sum_inventory(warehouse_a, warehouse_b, warehouse_c)
```

### Correction

```python
# GOOD: Parallel API calls
import concurrent.futures

def check_inventory(sku: str):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(check_warehouse, "a", sku),
            executor.submit(check_warehouse, "b", sku),
            executor.submit(check_warehouse, "c", sku)
        ]
        results = [f.result(timeout=2) for f in futures]
    return sum(results)
    # Total: ~500ms (parallel)
```

---

## Anti-Pattern 3: Missing Timeouts

### Problem

```python
# BAD: No timeout on external call
def get_weather(city: str):
    response = requests.get(f"{WEATHER_API}/{city}")  # Could hang forever!
    return response.json()
```

### Correction

```python
# GOOD: Timeout with graceful fallback
def get_weather(city: str):
    try:
        response = requests.get(f"{WEATHER_API}/{city}", timeout=3)
        return response.json()
    except requests.Timeout:
        return {"error": "Weather service temporarily unavailable"}
    except requests.RequestException as e:
        logger.error(f"Weather API error: {e}")
        return {"error": "Could not retrieve weather"}
```

---

## Anti-Pattern 4: Sensitive Data in Logs

### Problem

```python
# BAD: Logging sensitive information
def process_payment(card_number: str, cvv: str):
    logger.info(f"Processing payment for card {card_number}")  # PCI violation!
    logger.debug(f"CVV: {cvv}")  # Never do this!
```

### Correction

```python
# GOOD: Log safely
def process_payment(card_number: str, cvv: str):
    last_four = card_number[-4:] if len(card_number) >= 4 else "****"
    logger.info(f"Processing payment for card ending in {last_four}")
    # Never log CVV, full card number, or SSN
```

---

## Anti-Pattern 5: No Verification Before PHI Access

### Problem

```python
# BAD: Immediate PHI access without verification
def get_medical_records(patient_id: str):
    records = database.get_records(patient_id)
    return format_records(records)  # HIPAA violation!
```

### Correction

```python
# GOOD: Check verification first
def get_medical_records(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
    patient_id = args.get("patient_id", "")
    raw_data = raw_data or {}
    global_data = raw_data.get("global_data", {})

    if not global_data.get("verified"):
        return SwaigFunctionResult(
            "I need to verify your identity first. "
            "What is your date of birth?"
        )

    if global_data.get("verified_patient_id") != patient_id:
        return SwaigFunctionResult(
            "I can only access records for the verified patient."
        )

    records = database.get_records(patient_id)
    return format_records(records)
```

---

## Anti-Pattern 6: Hardcoded Configuration

### Problem

```python
# BAD: Hardcoded values
class MyAgent(AgentBase):
    def __init__(self):
        self.api_key = "sk-12345abcde"  # Security risk!
        self.db_host = "prod-db.company.com"  # Inflexible
```

### Correction

```python
# GOOD: Environment configuration
import os

class MyAgent(AgentBase):
    def __init__(self):
        self.api_key = os.getenv("API_KEY")
        if not self.api_key:
            raise ValueError("API_KEY environment variable required")

        self.db_host = os.getenv("DB_HOST", "localhost")
```

---

## Anti-Pattern 7: No Fillers for Slow Operations

### Problem

```python
# BAD: Silent while processing
@self.tool(description="Search database")
def search_records(query: str):
    time.sleep(3)  # User hears silence!
    return results
```

### Correction

```python
# GOOD: Fillers keep user engaged
@self.tool(
    description="Search database",
    fillers=[
        "Searching our records...",
        "Let me look that up...",
        "One moment while I search..."
    ]
)
def search_records(query: str):
    time.sleep(3)  # User hears filler
    return results
```

---

## Anti-Pattern 8: Ignoring Post-Process for Transfers

### Problem

```python
# BAD: Transfer interrupts response
def transfer_call(department: str):
    return (
        SwaigFunctionResult("Transferring you now...")
        .add_action("transfer", {"dest": "/support"})
        # Transfer happens immediately, user may not hear message!
    )
```

### Correction

```python
# GOOD: Post-process allows message to complete
def transfer_call(department: str):
    return (
        SwaigFunctionResult("Transferring you now...")
        .add_action("transfer", {"dest": "/support"}, post_process=True)
        # Message plays fully, then transfer occurs
    )
```

---

## Summary Checklist

- [ ] Prompts are concise and structured
- [ ] External calls have timeouts
- [ ] Slow operations use parallel execution
- [ ] Sensitive data never logged
- [ ] PHI access requires verification
- [ ] Configuration from environment
- [ ] Fillers for operations > 1 second
- [ ] Post-process for transfers and hangups
