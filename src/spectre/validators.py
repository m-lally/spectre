"""
Input validation for Spectre OSINT tool.

This module provides validation functions for various identifier types used in OSINT searches.
Each validator checks format, normalizes the input, and returns a structured result with
validation status, normalized value, and error message if applicable.

Supported validators:
- Email addresses
- Phone numbers (with international format)
- Names (basic validation)
- IP addresses (IPv4 and IPv6)
- Usernames
- Domain names
- MAC addresses
- Cryptocurrency addresses
- CVE IDs
- Software names
"""

import re
from typing import Any, Dict, Optional, Tuple

import phonenumbers
from email_validator import EmailNotValidError, validate_email


class ValidationError(Exception):
    """
    Custom exception for validation errors.
    
    Raised when input validation fails and the error needs to be
    propagated as an exception rather than returned in a dict.
    """
    pass


def validate_email_address(email: Optional[str]) -> Dict[str, Any]:
    """
    Validate an email address.
    
    Uses the email_validator library to check email format and normalize
    the address to a standard form (lowercase, properly formatted).
    
    Args:
        email: Email address to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if email is valid
        - normalized: Normalized email address (lowercase, formatted)
        - error: Error message if invalid, None otherwise
    """
    if not email:
        return {"valid": True, "normalized": None, "error": None}
    
    try:
        emailinfo = validate_email(email, check_deliverability=False)
        normalized = emailinfo.normalized.lower()
        return {"valid": True, "normalized": normalized, "error": None}
    except EmailNotValidError as e:
        return {"valid": False, "normalized": None, "error": str(e)}


def validate_phone_number(phone: Optional[str]) -> Dict[str, Any]:
    """
    Validate a phone number with international code.
    
    Uses the phonenumbers library to parse and validate phone numbers.
    Supports international formats and normalizes to E164 format.
    
    Args:
        phone: Phone number to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if phone number is valid
        - normalized: Normalized phone number in E164 format
        - error: Error message if invalid, None otherwise
    """
    if not phone:
        return {"valid": True, "normalized": None, "error": None}
    
    try:
        parsed = phonenumbers.parse(phone, None)
        
        if not phonenumbers.is_valid_number(parsed):
            return {"valid": False, "normalized": None, "error": "Invalid phone number"}
        
        normalized = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        return {"valid": True, "normalized": normalized, "error": None}
    except phonenumbers.NumberParseException as e:
        return {"valid": False, "normalized": None, "error": str(e)}
    except Exception as e:
        return {"valid": False, "normalized": None, "error": str(e)}


def validate_name(name: Optional[str]) -> Dict[str, Any]:
    """
    Validate a name (basic validation).
    
    Performs basic validation on names, checking for minimum length
    and valid characters. Normalizes by removing extra whitespace.
    
    Args:
        name: Name to validate (None or empty is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if name is valid
        - normalized: Normalized name (whitespace normalized)
        - error: Error message if invalid, None otherwise
    """
    if not name or not name.strip():
        return {"valid": True, "normalized": None, "error": None}
    
    # Normalize whitespace
    normalized = " ".join(name.split())
    
    # Check minimum length
    if len(normalized) < 2:
        return {"valid": False, "normalized": None, "error": "Name is too short"}
    
    # Check for valid characters (letters, spaces, hyphens, apostrophes)
    if not re.match(r"^[\w\s\-']+$", normalized, re.UNICODE):
        return {"valid": False, "normalized": None, "error": "Name contains invalid characters"}
    
    return {"valid": True, "normalized": normalized, "error": None}


def validate_ip(ip: Optional[str]) -> Dict[str, Any]:
    """
    Validate IP address (IPv4 or IPv6).
    
    Validates both IPv4 and IPv6 address formats using Python's
    ipaddress module for robust validation.
    
    Args:
        ip: IP address string to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if IP is valid
        - normalized: Normalized IP address
        - error: Error message if invalid, None otherwise
    """
    if not ip:
        return {"valid": True, "normalized": None, "error": None}
    
    import ipaddress
    
    try:
        ipaddress.ip_address(ip)
        return {"valid": True, "normalized": ip, "error": None}
    except ValueError:
        return {"valid": False, "normalized": None, "error": "Invalid IP address format"}


def validate_username(username: Optional[str]) -> Dict[str, Any]:
    """
    Validate username.
    
    Validates username format, checking for valid characters and length.
    Normalizes to lowercase for consistency.
    
    Args:
        username: Username string to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if username is valid
        - normalized: Normalized username (lowercase)
        - error: Error message if invalid, None otherwise
    """
    if not username:
        return {"valid": True, "normalized": None, "error": None}
    
    # Check username format: 3-30 characters, alphanumeric plus underscore and hyphen
    if not re.match(r"^[a-zA-Z0-9_-]{3,30}$", username):
        return {
            "valid": False,
            "normalized": None,
            "error": "Username must be 3-30 characters and contain only letters, numbers, underscores, and hyphens",
        }
    
    return {"valid": True, "normalized": username.lower(), "error": None}


def validate_all_inputs(
    email: Optional[str] = None,
    phone: Optional[str] = None,
    name: Optional[str] = None,
    ip: Optional[str] = None,
    username: Optional[str] = None,
    domain: Optional[str] = None,
    mac_address: Optional[str] = None,
    crypto_address: Optional[str] = None,
    cve_id: Optional[str] = None,
    software: Optional[str] = None,
) -> Dict[str, Dict]:
    """
    Validate all input fields at once.
    
    This is a convenience function that validates all identifier types
    in a single call. It ensures at least one valid identifier is provided
    and returns validation results for each field.
    
    Args:
        email: Email address to validate
        phone: Phone number to validate
        name: Person name to validate
        ip: IP address to validate
        username: Username to validate
        domain: Domain name to validate
        mac_address: MAC address to validate
        crypto_address: Cryptocurrency address to validate
        cve_id: CVE ID to validate
        software: Software name to validate
    
    Returns:
        Dictionary with validation results for each field plus an "overall" key:
        - Each field key contains: valid, normalized, error
        - "overall" contains: valid (bool), error (str or None)
    """
    results = {
        "email": validate_email_address(email),
        "phone": validate_phone_number(phone),
        "name": validate_name(name),
        "ip": validate_ip(ip),
        "username": validate_username(username),
        "domain": validate_domain(domain),
        "mac_address": validate_mac_address(mac_address),
        "crypto_address": validate_crypto_address(crypto_address),
        "cve_id": validate_cve_id(cve_id),
        "software": validate_software(software),
    }
    
    # Check that at least one valid identifier was provided
    has_valid = any(
        r["valid"] and r["normalized"] is not None
        for r in results.values()
    )
    
    results["overall"] = {
        "valid": has_valid,
        "error": None if has_valid else "At least one valid identifier is required",
    }
    
    return results


def validate_domain(domain: Optional[str]) -> Dict[str, Any]:
    """
    Validate domain name.
    
    Performs basic domain name format validation and normalizes to lowercase.
    
    Args:
        domain: Domain name to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if domain is valid
        - normalized: Normalized domain (lowercase)
        - error: Error message if invalid, None otherwise
    """
    if not domain:
        return {"valid": True, "normalized": None, "error": None}
    
    import re
    
    # Basic domain validation pattern
    pattern = r"^[a-zA-Z0-9][a-zA-Z0-9-]{0,61}[a-zA-Z0-9]\.[a-zA-Z]{2,}$"
    if not re.match(pattern, domain.lower()):
        return {"valid": False, "normalized": None, "error": "Invalid domain format"}
    
    return {"valid": True, "normalized": domain.lower(), "error": None}


def validate_mac_address(mac: Optional[str]) -> Dict[str, Any]:
    """
    Validate MAC address.
    
    Validates MAC address format and normalizes to colon-separated format.
    Accepts various separator formats (colon, hyphen, dot, or none).
    
    Args:
        mac: MAC address to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if MAC is valid
        - normalized: Normalized MAC in XX:XX:XX:XX:XX:XX format
        - error: Error message if invalid, None otherwise
    """
    if not mac:
        return {"valid": True, "normalized": None, "error": None}
    
    import re
    
    # Remove all separators and convert to uppercase
    mac_clean = mac.upper().replace("-", "").replace(":", "").replace(".", "")
    
    # Check for valid 12-character hex string
    if not re.match(r"^[0-9A-F]{12}$", mac_clean):
        return {"valid": False, "normalized": None, "error": "Invalid MAC address format"}
    
    # Normalize to colon-separated format
    normalized = ":".join([mac_clean[i:i+2] for i in range(0, 12, 2)])
    
    return {"valid": True, "normalized": normalized, "error": None}


def validate_crypto_address(address: Optional[str]) -> Dict[str, Any]:
    """
    Validate cryptocurrency address (basic validation).
    
    Performs basic length validation for cryptocurrency addresses.
    Full validation would require blockchain-specific logic.
    
    Args:
        address: Cryptocurrency address to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if address is valid
        - normalized: Original address (no normalization applied)
        - error: Error message if invalid, None otherwise
    """
    if not address:
        return {"valid": True, "normalized": None, "error": None}
    
    # Basic validation - check reasonable length (20-100 characters)
    if len(address) < 20 or len(address) > 100:
        return {"valid": False, "normalized": None, "error": "Invalid cryptocurrency address length"}
    
    return {"valid": True, "normalized": address, "error": None}


def validate_cve_id(cve: Optional[str]) -> Dict[str, Any]:
    """
    Validate CVE ID format.
    
    Validates CVE (Common Vulnerabilities and Exposures) ID format.
    Expected format: CVE-YYYY-NNNN or CVE-YYYY-NNNNNNN
    
    Args:
        cve: CVE ID to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if CVE ID is valid
        - normalized: Normalized CVE ID (uppercase)
        - error: Error message if invalid, None otherwise
    """
    if not cve:
        return {"valid": True, "normalized": None, "error": None}
    
    import re
    
    # CVE ID format: CVE-YYYY-NNNN (4+ digits)
    pattern = r"^CVE-\d{4}-\d{4,}$"
    if not re.match(pattern, cve.upper()):
        return {"valid": False, "normalized": None, "error": "Invalid CVE ID format (use CVE-YYYY-NNNN)"}
    
    return {"valid": True, "normalized": cve.upper(), "error": None}


def validate_software(software: Optional[str]) -> Dict[str, Any]:
    """
    Validate software name.
    
    Performs basic validation on software names, checking for empty strings
    and normalizing whitespace.
    
    Args:
        software: Software name to validate (None is considered valid/optional)
    
    Returns:
        Dictionary with keys:
        - valid: Boolean indicating if software name is valid
        - normalized: Normalized software name (whitespace trimmed)
        - error: Error message if invalid, None otherwise
    """
    if not software:
        return {"valid": True, "normalized": None, "error": None}
    
    # Basic validation - check it's not empty after stripping
    if not software.strip():
        return {"valid": False, "normalized": None, "error": "Software name cannot be empty"}
    
    return {"valid": True, "normalized": software.strip(), "error": None}
