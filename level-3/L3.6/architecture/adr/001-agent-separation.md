# ADR 001: Agent Separation Strategy

## Status

Accepted

## Context

We need to decide how to structure multiple agents for the contact center.

## Decision

Use a Gateway Pattern with specialized agents:

- Gateway handles routing and verification
- Specialist agents handle domain logic
- Shared services for cross-cutting concerns

## Rationale

- Focused prompts perform better
- Independent scaling per domain
- Easier to maintain and test
- Clear ownership boundaries

## Consequences

- Need transfer handling between agents
- Shared state management required
- More complex deployment
