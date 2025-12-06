# ADR 002: Caller Verification Approach

## Status

Accepted

## Context

Healthcare regulations (HIPAA) require verification of caller identity before disclosing Protected Health Information (PHI). We need a verification approach that is:

- Secure (prevents unauthorized access)
- User-friendly (doesn't frustrate legitimate callers)
- Auditable (provides compliance trail)

## Decision

We will implement a **Two-Factor Verification** approach:

1. **Factor 1**: Something they have (caller ID / registered phone)
2. **Factor 2**: Something they know (DOB + last 4 SSN)

### Verification Flow

```diagram
1. Check caller ID against registered phones
   ├── Match found → Proceed to Factor 2
   └── No match → Request account number, then Factor 2

2. Factor 2 verification
   ├── Request DOB
   ├── Request last 4 of SSN
   └── Verify against patient record

3. On success
   ├── Set verified=true in metadata
   ├── Log verification event (no PHI)
   └── Grant access to PHI functions

4. On failure (3 attempts max)
   ├── Log failure event
   ├── Offer callback option
   └── Lock verification for 15 minutes
```

## Alternatives Considered

### Option A: PIN-based Verification

- Pre-assigned PIN for each patient
- Pros: Simple, fast
- Cons: PINs get forgotten, need distribution mechanism

### Option B: Knowledge-Based Authentication (KBA)

- Multiple questions (address, provider name, etc.)
- Pros: Multiple data points
- Cons: Information often available publicly, slower

### Option C: DOB + Partial SSN (Selected)

- Date of birth + last 4 digits of SSN
- Pros: Universally known by patients, not fully public
- Cons: SSN has sensitivity concerns

### Option D: Callback Verification

- Hang up and call registered number
- Pros: Very secure
- Cons: Poor experience, doesn't work for new patients

## Rationale

DOB + Partial SSN was selected because:

1. **Patient Familiarity**: Patients know these values
2. **Balance**: Reasonable security without excessive friction
3. **Industry Standard**: Common in healthcare
4. **Partial Data**: Last 4 SSN limits exposure risk

## Security Controls

1. **Attempt Limiting**: 3 failures = 15-minute lockout
2. **Recording Pause**: SSN collected with recording paused
3. **No Logging**: SSN never logged, only verification result
4. **Secure Comparison**: Timing-safe comparison to prevent attacks

## Consequences

### Positive

- HIPAA-compliant verification
- Familiar process for patients
- Clear audit trail
- Reasonable user experience

### Negative

- SSN collection requires careful handling
- Some patients uncomfortable with SSN
- Need to handle edge cases (no SSN on file)

### Mitigations

- Always pause recording for SSN
- Offer alternative verification for edge cases
- Clear disclosure of why SSN is needed

## Compliance Notes

- Verification attempts logged without PHI
- Successful verifications logged with patient ID
- All logs include timestamp and call ID
- Retention per HIPAA requirements

## References

- HIPAA Security Rule § 164.312(d)
- Healthcare Industry Verification Standards
