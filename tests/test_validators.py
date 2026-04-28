"""
Tests for input validators.
"""

import pytest

from spectre.validators import (
    validate_all_inputs,
    validate_email_address,
    validate_ip,
    validate_name,
    validate_phone_number,
    validate_username,
)


class TestEmailValidation:
    """Test email validation."""
    
    def test_valid_email(self):
        """Test valid email address."""
        result = validate_email_address("user@example.com")
        assert result["valid"] is True
        assert result["normalized"] == "user@example.com"
    
    def test_invalid_email(self):
        """Test invalid email address."""
        result = validate_email_address("invalid-email")
        assert result["valid"] is False
        assert result["error"] is not None
    
    def test_email_normalization(self):
        """Test email normalization."""
        result = validate_email_address("User@Example.COM")
        assert result["valid"] is True
        assert result["normalized"].lower() == "user@example.com"


class TestPhoneValidation:
    """Test phone number validation."""
    
    def test_valid_phone_with_code(self):
        """Test valid phone number with international code."""
        result = validate_phone_number("+14155552671")
        assert result["valid"] is True
        assert result["normalized"] is not None
        assert result["error"] is None
    
    def test_invalid_phone(self):
        """Test invalid phone number."""
        result = validate_phone_number("123")
        assert result["valid"] is False
        assert result["normalized"] is None
        assert result["error"] is not None
    
    def test_phone_formatting(self):
        """Test phone number formatting to E.164."""
        result = validate_phone_number("+14155551234")
        assert result["valid"] is True
        assert result["normalized"].startswith("+")


class TestNameValidation:
    """Test name validation."""
    
    def test_valid_name(self):
        """Test valid name."""
        result = validate_name("John Doe")
        assert result["valid"] is True
        assert result["error"] is None
    
    def test_empty_name(self):
        """Test empty name."""
        result = validate_name("")
        assert result["valid"] is True  # Empty name is valid (optional field)
        assert result["normalized"] is None
    
    def test_name_normalization(self):
        """Test name normalization."""
        result = validate_name("  John   Doe  ")
        assert result["valid"] is True
        assert result["error"] is None
    
    def test_invalid_characters(self):
        """Test name with invalid characters."""
        result = validate_name("John@Doe")
        assert result["valid"] is False
        assert result["error"] is not None


class TestIPValidation:
    """Test IP address validation."""
    
    def test_valid_ipv4(self):
        """Test valid IPv4 address."""
        result = validate_ip("8.8.8.8")
        assert result["valid"] is True
        assert result["normalized"] == "8.8.8.8"
    
    def test_invalid_ip(self):
        """Test invalid IP address."""
        result = validate_ip("999.999.999.999")
        assert result["valid"] is False
        assert result["error"] is not None


class TestUsernameValidation:
    """Test username validation."""
    
    def test_valid_username(self):
        """Test valid username."""
        result = validate_username("john_doe")
        assert result["valid"] is True
        assert result["normalized"] == "john_doe"
    
    def test_invalid_username_too_short(self):
        """Test username too short."""
        result = validate_username("ab")
        assert result["valid"] is False
        assert result["error"] is not None
    
    def test_invalid_username_special_chars(self):
        """Test username with invalid characters."""
        result = validate_username("john@doe")
        assert result["valid"] is False
        assert result["error"] is not None


class TestValidateAllInputs:
    """Test comprehensive input validation."""
    
    def test_all_valid(self):
        """Test all valid inputs."""
        results = validate_all_inputs(
            email="user@example.com",
            phone="+14155552671",
            name="John Doe",
        )
        assert results["email"]["valid"] is True
        assert results["phone"]["valid"] is True
        assert results["name"]["valid"] is True
        assert results["overall"]["valid"] is True
    
    def test_partial_valid(self):
        """Test partial valid inputs."""
        results = validate_all_inputs(email="user@example.com")
        assert results["email"]["valid"] is True
        assert results["overall"]["valid"] is True
    
    def test_all_invalid(self):
        """Test all invalid inputs."""
        results = validate_all_inputs(
            email="invalid",
            phone="123",
            name="",
        )
        assert results["email"]["valid"] is False
        assert results["phone"]["valid"] is False
        # Overall should be invalid since email and phone are invalid and name is empty
        assert results["overall"]["valid"] is False
    
    def test_with_ip(self):
        """Test with IP address."""
        results = validate_all_inputs(ip="8.8.8.8")
        assert results["ip"]["valid"] is True
        assert results["overall"]["valid"] is True
    
    def test_with_username(self):
        """Test with username."""
        results = validate_all_inputs(username="john_doe")
        assert results["username"]["valid"] is True
        assert results["overall"]["valid"] is True
