# ADR 001: Multi-Agent Structure

## Status

Accepted

## Context

We need to design the agent architecture for a healthcare contact center that handles appointments, billing, and medical inquiries. The system must be maintainable, scalable, and compliant with HIPAA regulations.

## Decision

We will use a **Gateway Pattern** with specialized agents:

1. **Single Gateway Agent** as the entry point
2. **Specialized Agents** for each domain (appointments, billing, medical)
3. **Shared Services** for cross-cutting concerns

### Alternatives Considered

#### Option A: Monolithic Agent

- Single agent with all functions
- Pros: Simple deployment, no routing complexity
- Cons: Large prompt, hard to maintain, violates single responsibility

#### Option B: Direct Routing

- Separate phone numbers per department
- Pros: Simple routing, clear separation
- Cons: Poor caller experience, requires caller to know correct number

#### Option C: Gateway Pattern (Selected)

- Gateway handles routing, specialists handle domain logic
- Pros: Clean separation, scalable, maintainable
- Cons: Slightly more complex, requires transfer handling

## Rationale

The Gateway Pattern was selected because:

1. **Separation of Concerns**: Each agent has a focused responsibility
2. **Prompt Efficiency**: Smaller, focused prompts perform better
3. **Independent Scaling**: Can scale agents independently based on load
4. **Maintenance**: Teams can own specific agents
5. **Compliance**: Easier to audit and secure smaller, focused components

## Consequences

### Positive

- Clear ownership and responsibility
- Easier testing and debugging
- Better performance with focused prompts
- Simpler compliance auditing

### Negative

- Transfer latency between agents
- Need to manage shared state
- More complex deployment

### Mitigations

- Use post-process transfers to minimize latency
- Implement shared state service
- Use infrastructure-as-code for deployment

## References

- SignalWire Multi-Agent Documentation
- Healthcare Contact Center Best Practices
