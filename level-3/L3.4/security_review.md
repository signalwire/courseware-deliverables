# Security Review Checklist

This document provides a security review checklist for the secure banking agent implementation.

## Authentication

- [x] Endpoint authentication configured via environment variables
- [x] Credentials loaded from `SWML_BASIC_AUTH_USER` and `SWML_BASIC_AUTH_PASSWORD` env vars
- [x] No hardcoded secrets in code
- [x] Basic auth applied to SWML endpoints

## Caller Verification

- [x] Account lookup by account number
- [x] PIN verification with SHA-256 hashing
- [x] Constant-time comparison to prevent timing attacks
- [x] Attempt limiting (3 attempts max)
- [x] Account lockout after failed attempts
- [x] Verification required for all sensitive operations
- [x] Verification state stored in call metadata

## Data Protection

### Recording Controls

- [x] Recording paused during PIN entry
- [x] Recording paused during card collection
- [x] Recording resumed after sensitive data processed
- [x] `secure=True` flag on sensitive functions

### Data Handling

- [x] No full card numbers in logs (last 4 only)
- [x] No PIN values ever logged
- [x] Last 4 digits only stored in metadata
- [x] Simulated payment tokenization in place

## Input Security

### Input Validation

- [x] Input length limits enforced (max 100 chars)
- [x] Control character removal
- [x] Input sanitization applied

### Injection Protection

- [x] Prompt injection pattern detection
- [x] Dangerous patterns logged as security events
- [x] Filtered input returned for suspicious patterns

### Protected Patterns

- "ignore previous"
- "system prompt"
- "you are now"
- "pretend to be"
- "reveal instructions"
- "disregard all"
- "new instructions"

## Security Logging

### Event Types Logged

- [x] VERIFICATION_START - Account verification initiated
- [x] ACCOUNT_NOT_FOUND - Invalid account lookup
- [x] VERIFICATION_SUCCESS - Successful PIN verification
- [x] PIN_FAILURE - Failed PIN attempt
- [x] ACCOUNT_LOCKED - Account locked due to failures
- [x] UNAUTHORIZED_ACCESS_ATTEMPT - Access without verification
- [x] PAYMENT_PROCESSED - Payment completed
- [x] INJECTION_ATTEMPT - Suspicious input detected

### Log Security

- [x] Sensitive data excluded from logs
- [x] Timestamps included on all events
- [x] Call ID correlation for audit trail
- [x] Separate security log file

## Prompt Security

### Instructions

- [x] Clear instructions to not reveal prompts
- [x] Boundaries on agent behavior defined
- [x] Refusal patterns for suspicious requests
- [x] "I can help with banking" deflection for probing

### Protected Behaviors

- [x] Agent won't reveal system instructions
- [x] Agent won't pretend to be different assistant
- [x] Agent won't bypass verification
- [x] Agent reports suspicious activity

## Compliance Considerations

### PCI-DSS (Payment Card)

- [x] Card data collected with recording paused
- [x] Full card numbers never logged
- [x] Only last 4 digits retained
- [x] Secure function flag for card collection
- [ ] Note: Production requires PCI-compliant payment processor

### GLBA (Banking)

- [x] Customer verification before account access
- [x] Audit trail for account inquiries
- [x] Access controls enforced

## Testing Verification

### Verification Flow Tests

```bash
# Test verification start
swaig-test secure_agent.py --exec start_verification \
  --arg account_number="ACC123456"

# Test correct PIN
swaig-test secure_agent.py --exec verify_pin \
  --arg pin="1234" \
  --meta pending_account="ACC123456" \
  --meta pin_attempts="0"

# Test incorrect PIN
swaig-test secure_agent.py --exec verify_pin \
  --arg pin="0000" \
  --meta pending_account="ACC123456" \
  --meta pin_attempts="2"
```

### Access Control Tests

```bash
# Test balance without verification (should fail)
swaig-test secure_agent.py --exec get_balance \
  --meta verified="false"

# Test balance with verification (should succeed)
swaig-test secure_agent.py --exec get_balance \
  --meta verified="true"
```

### Security Log Verification

```bash
# Check security events logged
cat security.log | grep "VERIFICATION"
cat security.log | grep "INJECTION"
```

## Recommendations for Production

1. **Use Hardware Security Module (HSM)** for PIN storage
2. **Implement rate limiting** at network level
3. **Add IP allowlisting** for SWML endpoints
4. **Enable TLS 1.3** for all communications
5. **Integrate with SIEM** for security monitoring
6. **Regular penetration testing** of voice interface
7. **PCI-compliant payment processor** integration
8. **Multi-factor authentication** for high-value transactions

## Sign-Off

| Review Area | Reviewer | Date | Status |
|-------------|----------|------|--------|
| Authentication | | | Pending |
| Verification | | | Pending |
| Data Protection | | | Pending |
| Input Security | | | Pending |
| Logging | | | Pending |
| Compliance | | | Pending |
