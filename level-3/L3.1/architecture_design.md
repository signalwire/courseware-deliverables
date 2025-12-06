# Healthcare Contact Center Architecture Design

## System Overview

This document describes the architecture for a healthcare contact center system with multiple specialized agents, secure patient verification, and HIPAA-compliant data handling.

## Architecture Diagram

```diagram
                                   ┌─────────────────┐
                                   │   SignalWire    │
                                   │    Platform     │
                                   └────────┬────────┘
                                            │
                                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Gateway Agent                            │
│  - Call routing                                                 │
│  - Initial triage                                               │
│  - Patient identification                                       │
└────────┬─────────────────┬─────────────────┬────────────────────┘
         │                 │                 │
         ▼                 ▼                 ▼
┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│ Appointments│   │   Billing   │   │   Medical   │
│    Agent    │   │    Agent    │   │    Agent    │
│             │   │             │   │             │
│ - Schedule  │   │ - Balance   │   │ - Refills   │
│ - Reschedule│   │ - Payments  │   │ - Questions │
│ - Cancel    │   │ - Insurance │   │ - Records   │
└─────────────┘   └─────────────┘   └─────────────┘
         │                │                │
         └────────────────┼────────────────┘
                          │
                          ▼
              ┌───────────────────┐
              │   Shared Services │
              │  - Authentication │
              │  - State Manager  │
              │  - Audit Logger   │
              │  - PII Handler    │
              └───────────────────┘
```

## Component Descriptions

### Gateway Agent

- **Purpose**: Entry point for all calls, handles routing and initial verification
- **Responsibilities**:
  - Caller identification via phone number or DOB
  - Intent classification
  - Route to appropriate specialist agent
  - Handle overflow/after-hours

### Appointments Agent

- **Purpose**: Manage patient appointments
- **Functions**:
  - `check_availability`: View open slots
  - `schedule_appointment`: Book new appointments
  - `reschedule_appointment`: Change existing appointments
  - `cancel_appointment`: Cancel with confirmation

### Billing Agent

- **Purpose**: Handle financial inquiries and payments
- **Functions**:
  - `get_balance`: Check account balance
  - `make_payment`: Process payments (with recording pause)
  - `insurance_inquiry`: Insurance questions
  - `payment_plan`: Set up payment arrangements

### Medical Agent

- **Purpose**: Handle medical inquiries (limited scope)
- **Functions**:
  - `request_refill`: Prescription refill requests
  - `general_question`: Route to nurse line
  - `request_records`: Medical records requests

## Security Architecture

### Authentication Layers

1. **Endpoint Authentication**: Basic auth on all SWML endpoints
2. **Caller Verification**: DOB + last 4 SSN before accessing PHI
3. **Session Tokens**: Verification state persisted in metadata

### HIPAA Compliance

- Recording paused during sensitive data collection
- PHI never logged in plain text
- Audit trail for all PHI access
- Minimum necessary principle applied

### Data Flow Security

```diagram
Caller → Gateway (TLS) → Verification → [Verified State] → Specialist Agent
                                              ↓
                                         Audit Log (no PHI)
```

## State Management Strategy

### Global Data (Shared Configuration)

- Business hours
- Department phone numbers
- Compliance messages
- Holiday schedule

### Call Metadata (Per-Call State)

- Verification status
- Patient ID (verified)
- Call reason
- Ticket/case IDs
- Audit trail

## Scalability Considerations

### Horizontal Scaling

- Stateless agents behind load balancer
- External state store (Redis) for session data
- Multiple agent instances per specialty

### Performance Targets

- Cold start: < 2 seconds
- Function execution: < 500ms p95
- Transfer latency: < 100ms

## Error Handling

### Graceful Degradation

1. Agent failure → Transfer to human operator
2. Verification failure → Offer callback
3. API timeout → Cached response + escalation

### Recovery Procedures

- Automatic retry with exponential backoff
- Circuit breaker for external services
- Fallback prompts for system issues
