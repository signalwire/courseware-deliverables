# Architecture Overview

## System Design

This document describes the architecture for the Enterprise Contact Center capstone project.

## Design Principles

1. **Separation of Concerns**: Each agent handles a specific domain
2. **Security First**: Verification before sensitive operations
3. **Observable**: Comprehensive logging and metrics
4. **Scalable**: Stateless agents, external state management
5. **Resilient**: Graceful degradation and error handling

## Component Architecture

### Gateway Agent

**Responsibilities:**

- First point of contact for all calls
- Caller identification and verification
- Intent detection and routing
- After-hours handling

**Key Functions:**

- `identify_caller` - Match caller ID to customer
- `verify_identity` - Multi-factor verification
- `route_call` - Transfer to specialist

### Orders Agent

**Responsibilities:**

- Order status inquiries
- Order modifications
- Return processing
- Shipping updates

**Key Functions:**

- `get_order_status` - Look up order by ID
- `track_shipment` - Get shipping details
- `initiate_return` - Start return process
- `cancel_order` - Cancel if eligible

### Support Agent

**Responsibilities:**

- Technical troubleshooting
- Issue ticket creation
- Knowledge base queries
- Escalation handling

**Key Functions:**

- `troubleshoot` - Guided troubleshooting
- `create_ticket` - Create support ticket
- `escalate` - Transfer to specialist

## Data Flow

```diagram
                    ┌──────────────┐
                    │   Caller     │
                    └──────┬───────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────┐
│                    Gateway Agent                     │
│  1. Receive call                                     │
│  2. Identify caller (phone lookup)                   │
│  3. Verify identity (PIN/DOB)                        │
│  4. Detect intent                                    │
│  5. Route to specialist                              │
└──────────────────────────┬───────────────────────────┘
                           │
           ┌───────────────┼───────────────┐
           ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │   Orders   │  │  Support   │  │  Billing   │
    │   Agent    │  │   Agent    │  │   Agent    │
    └─────┬──────┘  └─────┬──────┘  └─────┬──────┘
          │               │               │
          └───────────────┼───────────────┘
                          ▼
              ┌───────────────────┐
              │  Shared Services  │
              │  - Auth           │
              │  - Logging        │
              │  - Metrics        │
              └───────────────────┘
```

## State Management

### Call Metadata (Per-Call)

- Verification status
- Customer ID
- Current context
- Ticket IDs

### Global Data (Shared)

- Business hours
- Company info
- Department routing

### External Storage (When Needed)

- Customer preferences
- Session persistence
- Cross-call correlation

## Security Architecture

### Authentication Layers

1. **Endpoint Auth**: Basic auth on SWML endpoints
2. **Caller Verification**: PIN + DOB before PHI access
3. **Function Security**: `secure=True` for sensitive ops

### Data Protection

- Recording pause for sensitive input
- No PII in logs
- Last-4-digits only for card/SSN

## Monitoring Strategy

### Metrics

- Call volume by agent
- Function latency percentiles
- Error rates
- Business KPIs (tickets, transfers)

### Logging

- Structured JSON format
- Call ID correlation
- Security event separation

### Alerting

- Error rate > 5%
- P95 latency > 2s
- No activity > 15 min
