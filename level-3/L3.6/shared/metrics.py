"""Prometheus metrics for enterprise contact center.

Capstone Deliverable: Metrics collection utilities.
"""

try:
    from prometheus_client import Counter, Histogram, start_http_server
    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False

if PROMETHEUS_AVAILABLE:
    FUNCTION_CALLS = Counter(
        'capstone_function_calls_total',
        'Function calls',
        ['agent', 'function', 'status']
    )

    FUNCTION_LATENCY = Histogram(
        'capstone_function_latency_seconds',
        'Function latency',
        ['agent', 'function'],
        buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
    )

    TICKETS_CREATED = Counter(
        'capstone_tickets_total',
        'Tickets created',
        ['agent', 'priority']
    )

    TRANSFERS_TOTAL = Counter(
        'capstone_transfers_total',
        'Call transfers',
        ['from_agent', 'to_department']
    )

    ERRORS_TOTAL = Counter(
        'capstone_errors_total',
        'Errors',
        ['agent', 'error_type']
    )


def start_metrics_server(port: int = 9090):
    """Start Prometheus metrics server."""
    if PROMETHEUS_AVAILABLE:
        start_http_server(port)
        return True
    return False


def record_function_call(
    agent: str,
    function: str,
    success: bool,
    duration_seconds: float = 0
):
    """Record a function call."""
    if not PROMETHEUS_AVAILABLE:
        return

    status = "success" if success else "error"
    FUNCTION_CALLS.labels(agent=agent, function=function, status=status).inc()

    if duration_seconds > 0:
        FUNCTION_LATENCY.labels(agent=agent, function=function).observe(duration_seconds)


def record_ticket(agent: str, priority: str):
    """Record ticket creation."""
    if not PROMETHEUS_AVAILABLE:
        return

    TICKETS_CREATED.labels(agent=agent, priority=priority).inc()


def record_transfer(from_agent: str, to_department: str):
    """Record call transfer."""
    if not PROMETHEUS_AVAILABLE:
        return

    TRANSFERS_TOTAL.labels(from_agent=from_agent, to_department=to_department).inc()


def record_error(agent: str, error_type: str):
    """Record an error."""
    if not PROMETHEUS_AVAILABLE:
        return

    ERRORS_TOTAL.labels(agent=agent, error_type=error_type).inc()
