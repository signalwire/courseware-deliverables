"""Authentication utilities for enterprise contact center.

Capstone Deliverable: Shared authentication functions.
"""

import hashlib
import hmac


def hash_pin(pin: str) -> str:
    """Hash a PIN for secure storage.

    Args:
        pin: Plain text PIN

    Returns:
        SHA-256 hash of the PIN
    """
    return hashlib.sha256(pin.encode()).hexdigest()


def verify_customer(provided_pin: str, stored_hash: str) -> bool:
    """Verify a PIN against stored hash using constant-time comparison.

    Args:
        provided_pin: PIN provided by customer
        stored_hash: Stored hash to compare against

    Returns:
        True if PIN matches, False otherwise
    """
    provided_hash = hash_pin(provided_pin)
    # Use constant-time comparison to prevent timing attacks
    return hmac.compare_digest(provided_hash, stored_hash)


def validate_account_format(account_number: str) -> bool:
    """Validate account number format.

    Args:
        account_number: Account number to validate

    Returns:
        True if valid format, False otherwise
    """
    # Simple validation - customize for your format
    if not account_number:
        return False

    # Remove common separators
    clean = account_number.replace("-", "").replace(" ", "")

    # Check length and alphanumeric
    return len(clean) >= 6 and clean.isalnum()


def mask_account(account_number: str) -> str:
    """Mask account number for display.

    Args:
        account_number: Full account number

    Returns:
        Masked version (e.g., "****1234")
    """
    if not account_number or len(account_number) < 4:
        return "****"

    return "*" * (len(account_number) - 4) + account_number[-4:]
