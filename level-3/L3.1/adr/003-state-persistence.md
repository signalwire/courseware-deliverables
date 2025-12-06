# ADR 003: State Persistence Strategy

## Status

Accepted

## Context

Our multi-agent system needs to maintain state across:

- Function calls within a single agent
- Transfers between agents
- Potential reconnections

We need a strategy that is fast, reliable, and doesn't leak sensitive data.

## Decision

We will use a **Hybrid State Management** approach:

1. **Call Metadata** for in-call state (primary)
2. **External Cache** for cross-call state (optional)
3. **Global Data** for configuration

### State Categories

| State Type | Storage | Lifetime | Example |
|------------|---------|----------|---------|
| Configuration | Global Data | Agent lifetime | Business hours |
| Verification | Metadata | Call lifetime | verified=true |
| Conversation | Metadata | Call lifetime | ticket_id |
| Preferences | External Cache | Days | language_pref |

### Implementation

```python
# Global data - set at agent init
self.set_global_data({
    "company_name": "Healthcare Inc",
    "business_hours": "8 AM - 6 PM"
})

# Global data - set per function call (persists for call duration)
return (
    SwaigFunctionResult("Verified!")
    .update_global_data({
        "verified": True,
        "patient_id": "P12345"
    })
)

# Reading global data
def get_balance(args: dict, raw_data: dict = None) -> SwaigFunctionResult:
    raw_data = raw_data or {}
    global_data = raw_data.get("global_data", {})
    if not global_data.get("verified"):
        return SwaigFunctionResult("Please verify first")
```

## Alternatives Considered

### Option A: Metadata Only

- All state in SignalWire metadata
- Pros: Simple, no external dependencies
- Cons: Lost on disconnect, limited size

### Option B: External Database

- All state in PostgreSQL/Redis
- Pros: Persistent, queryable, unlimited size
- Cons: Latency, complexity, cost

### Option C: Hybrid (Selected)

- Metadata for call state, external for persistence
- Pros: Fast for common case, persistent when needed
- Cons: Two systems to manage

## Rationale

Hybrid approach selected because:

1. **Performance**: Metadata is fastest for in-call state
2. **Simplicity**: No external deps for basic functionality
3. **Flexibility**: Can add persistence when needed
4. **Cost**: External storage only for what needs it

## Data Classification

### Metadata (In-Call)

```json
{
  "verified": true,
  "patient_id": "P12345",
  "ticket_id": "TKT-001",
  "transfer_reason": "billing",
  "call_start": "2024-01-15T10:30:00Z"
}
```

### Never Store in Metadata

- Full SSN
- Credit card numbers
- Medical diagnoses
- Full addresses

### External Cache (When Needed)

- Language preferences
- Previous interaction summary
- Callback scheduling

## Consequences

### Positive

- Fast access for common operations
- No external dependencies for basic calls
- Clear data lifecycle
- HIPAA-friendly (PHI only in verified scope)

### Negative

- State lost on disconnect (acceptable)
- Need external system for persistence
- Two mental models for state

### Mitigations

- Document state categories clearly
- Provide utility functions for common patterns
- Default to metadata, escalate to external only when needed

## Implementation Notes

1. Always check verification before accessing patient data
2. Use update_global_data() for atomic updates via SwaigFunctionResult
3. Include call_id in all state for correlation
4. Log state changes for audit trail (no PHI values)

## References

- SignalWire Metadata Documentation
- HIPAA Minimum Necessary Standard
