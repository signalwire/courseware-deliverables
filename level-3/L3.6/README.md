# Capstone Project: Enterprise Contact Center

A production-ready multi-agent voice AI system demonstrating all Level 1-3 concepts.

## Project Overview

This capstone implements an enterprise contact center with:

- Gateway agent for call routing and verification
- Orders agent for order management
- Support agent for technical assistance
- Shared services for authentication, logging, and metrics

## Architecture

```diagram
┌────────────────────────────────────────────────────┐
│                  SignalWire Platform               │
└────────────────────────┬───────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────┐
│                   Gateway Agent                    │
│  - Call routing       - Caller verification        │
│  - Intent detection   - Transfer handling          │
└──────────┬─────────────────────────┬───────────────┘
           │                         │
           ▼                         ▼
┌──────────────────┐     ┌───────────────────────────┐
│   Orders Agent   │     │     Support Agent         │
│  - Order status  │     │  - Troubleshooting        │
│  - Returns       │     │  - Ticket creation        │
│  - Tracking      │     │  - Escalation             │
└──────────────────┘     └───────────────────────────┘
           │                         │
           └────────────┬────────────┘
                        ▼
┌────────────────────────────────────────────────────┐
│                  Shared Services                   │
│  - Authentication    - Structured Logging          │
│  - Prometheus Metrics - Security Audit             │
└────────────────────────────────────────────────────┘
```

## Quick Start

```bash
# 1. Copy environment template
cp deployment/.env.example deployment/.env

# 2. Edit .env with your credentials
vi deployment/.env

# 3. Start with Docker Compose
cd deployment
docker-compose up -d

# 4. Verify health
curl http://localhost:3000/health
```

## Project Structure

```diagram
capstone/
├── README.md                 # This file
├── architecture/
│   ├── overview.md          # Architecture documentation
│   └── adr/                 # Architecture Decision Records
├── agents/
│   ├── gateway_agent.py     # Main entry point
│   ├── orders_agent.py      # Order management
│   └── support_agent.py     # Technical support
├── shared/
│   ├── auth.py              # Authentication utilities
│   ├── logging_config.py    # Structured logging
│   └── metrics.py           # Prometheus metrics
├── config/
│   ├── alerts.yml           # Prometheus alerts
│   └── dashboard.json       # Grafana dashboard
├── deployment/
│   ├── Dockerfile           # Container image
│   ├── docker-compose.yml   # Orchestration
│   └── .env.example         # Environment template
└── tests/
    └── test_agents.py       # Agent tests
```

## Features Demonstrated

### Level 1 Concepts

- AgentBase and class patterns
- Prompt configuration
- Voice/language settings
- Basic SWAIG functions

### Level 2 Concepts

- SwaigFunctionResult actions
- DataMap integrations
- Multi-agent architecture
- State management
- Call recording controls
- Transfer patterns

### Level 3 Concepts

- Architecture design patterns
- Security and compliance
- Performance optimization
- Monitoring and observability

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `SIGNALWIRE_SPACE_NAME` | SignalWire space | Yes |
| `SIGNALWIRE_PROJECT_ID` | Project ID | Yes |
| `SIGNALWIRE_TOKEN` | API token | Yes |
| `SWML_BASIC_AUTH_USER` | Basic auth username (auto-detected by SDK) | Yes |
| `SWML_BASIC_AUTH_PASSWORD` | Basic auth password (auto-detected by SDK) | Yes |
| `LOG_LEVEL` | Logging level | No (default: INFO) |
| `METRICS_PORT` | Prometheus port | No (default: 9090) |

## Testing

```bash
# Run tests
python -m pytest tests/

# Test individual agents
swaig-test agents/gateway_agent.py --dump-swml
swaig-test agents/orders_agent.py --list-tools
swaig-test agents/support_agent.py --exec create_ticket --arg issue="Test"
```

## Monitoring

- **Health**: `http://localhost:3000/health`
- **Metrics**: `http://localhost:9090/metrics`
- **Grafana**: Import `config/dashboard.json`

## Security

- All endpoints protected with basic auth
- Recording paused for sensitive data
- Caller verification required for account access
- Security events logged separately
- No PII in application logs

## License

Educational use for SignalWire AI Agents Certification.
