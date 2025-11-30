"""Prometheus metrics definitions for voice agent.

Lab 3.5 Deliverable: Standalone metrics module that can be imported
by agents for consistent metric collection.
"""

try:
    from prometheus_client import Counter, Histogram, Gauge, start_http_server
    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False
    print("Warning: prometheus_client not installed. Metrics disabled.")

if PROMETHEUS_AVAILABLE:
    # ============================================================
    # Call Metrics
    # ============================================================

    CALLS_TOTAL = Counter(
        'voice_agent_calls_total',
        'Total calls received',
        ['agent', 'status']
    )

    ACTIVE_CALLS = Gauge(
        'voice_agent_active_calls',
        'Currently active calls',
        ['agent']
    )

    CALL_DURATION = Histogram(
        'voice_agent_call_duration_seconds',
        'Call duration in seconds',
        ['agent', 'outcome'],
        buckets=[30, 60, 120, 180, 300, 600, 900, 1800]
    )

    # ============================================================
    # Function Metrics
    # ============================================================

    FUNCTION_CALLS = Counter(
        'voice_agent_function_calls_total',
        'Total function calls',
        ['agent', 'function', 'status']
    )

    FUNCTION_LATENCY = Histogram(
        'voice_agent_function_latency_seconds',
        'Function execution latency',
        ['agent', 'function'],
        buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
    )

    # ============================================================
    # Business Metrics
    # ============================================================

    TICKETS_CREATED = Counter(
        'voice_agent_tickets_total',
        'Support tickets created',
        ['agent', 'priority']
    )

    TRANSFERS_TOTAL = Counter(
        'voice_agent_transfers_total',
        'Call transfers',
        ['agent', 'department']
    )

    RESOLUTIONS_TOTAL = Counter(
        'voice_agent_resolutions_total',
        'Issues resolved by agent',
        ['agent', 'resolution_type']
    )

    CUSTOMER_SATISFACTION = Histogram(
        'voice_agent_satisfaction_score',
        'Customer satisfaction scores (1-5)',
        ['agent'],
        buckets=[1, 2, 3, 4, 5]
    )

    # ============================================================
    # Error Metrics
    # ============================================================

    ERRORS_TOTAL = Counter(
        'voice_agent_errors_total',
        'Total errors',
        ['agent', 'function', 'error_type']
    )

    VERIFICATION_FAILURES = Counter(
        'voice_agent_verification_failures_total',
        'Failed verification attempts',
        ['agent', 'reason']
    )

    # ============================================================
    # System Metrics
    # ============================================================

    EXTERNAL_API_LATENCY = Histogram(
        'voice_agent_external_api_latency_seconds',
        'External API call latency',
        ['agent', 'api_name'],
        buckets=[0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
    )

    EXTERNAL_API_ERRORS = Counter(
        'voice_agent_external_api_errors_total',
        'External API errors',
        ['agent', 'api_name', 'error_type']
    )


def start_metrics_server(port: int = 9090):
    """Start Prometheus metrics HTTP server.

    Args:
        port: Port number for metrics server (default 9090)
    """
    if not PROMETHEUS_AVAILABLE:
        print("Prometheus client not available. Metrics server not started.")
        return False

    try:
        start_http_server(port)
        print(f"Prometheus metrics server started on port {port}")
        return True
    except Exception as e:
        print(f"Failed to start metrics server: {e}")
        return False


# ============================================================
# Helper Functions
# ============================================================

def record_function_call(agent: str, function: str, success: bool, duration_seconds: float):
    """Record a function call with all relevant metrics.

    Args:
        agent: Agent name
        function: Function name
        success: Whether call succeeded
        duration_seconds: Execution time in seconds
    """
    if not PROMETHEUS_AVAILABLE:
        return

    status = "success" if success else "error"

    FUNCTION_CALLS.labels(agent=agent, function=function, status=status).inc()
    FUNCTION_LATENCY.labels(agent=agent, function=function).observe(duration_seconds)


def record_error(agent: str, function: str, error_type: str):
    """Record an error occurrence.

    Args:
        agent: Agent name
        function: Function where error occurred
        error_type: Type/category of error
    """
    if not PROMETHEUS_AVAILABLE:
        return

    ERRORS_TOTAL.labels(agent=agent, function=function, error_type=error_type).inc()


def record_ticket(agent: str, priority: str):
    """Record ticket creation.

    Args:
        agent: Agent name
        priority: Ticket priority (low/medium/high)
    """
    if not PROMETHEUS_AVAILABLE:
        return

    TICKETS_CREATED.labels(agent=agent, priority=priority).inc()


def record_transfer(agent: str, department: str):
    """Record call transfer.

    Args:
        agent: Agent name
        department: Target department
    """
    if not PROMETHEUS_AVAILABLE:
        return

    TRANSFERS_TOTAL.labels(agent=agent, department=department).inc()
