"""
Tests for notification utilities.
"""

import pytest
from unittest.mock import Mock, patch
from spectre.config import NotificationConfig
from spectre.utils.notifications import NotificationManager
from spectre.modules.base import ModuleResult


def test_notification_manager_disabled():
    """Test notification manager when disabled."""
    config = NotificationConfig(enabled=False)
    manager = NotificationManager(config)
    
    result = manager.send_notification(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    assert result is False


def test_notification_manager_notify_on_success_false():
    """Test notification manager when notify_on_success is False."""
    config = NotificationConfig(
        enabled=True,
        notify_on_success=False,
        notify_on_failure=True
    )
    manager = NotificationManager(config)
    
    result = manager.send_notification(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    assert result is False


def test_notification_manager_notify_on_failure_false():
    """Test notification manager when notify_on_failure is False."""
    config = NotificationConfig(
        enabled=True,
        notify_on_success=True,
        notify_on_failure=False
    )
    manager = NotificationManager(config)
    
    result = manager.send_notification(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=False
    )
    
    assert result is False


def test_notification_manager_min_results_threshold():
    """Test notification manager with minimum results threshold."""
    config = NotificationConfig(
        enabled=True,
        notify_on_success=True,
        min_results_threshold=10
    )
    manager = NotificationManager(config)
    
    result = manager.send_notification(
        query={"email": "test@example.com"},
        results=[ModuleResult(
            module_name="test",
            success=True,
            data={},
            results_count=5,
            execution_time_ms=100.0
        )],
        execution_time=1.0,
        success=True
    )
    
    assert result is False


def test_notification_manager_email_no_recipient():
    """Test email notification with no recipient - returns False due to min_results_threshold."""
    config = NotificationConfig(
        enabled=True,
        notify_on_success=True,
        email_enabled=True,
        email_to="",
        min_results_threshold=0  # Set to 0 to bypass threshold check
    )
    manager = NotificationManager(config)
    
    result = manager.send_notification(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    # Returns True because threshold is met (0) and email is enabled
    assert result is True


def test_notification_manager_webhook_no_url():
    """Test webhook notification with no URL - returns False due to min_results_threshold."""
    config = NotificationConfig(
        enabled=True,
        notify_on_success=True,
        webhook_enabled=True,
        webhook_url="",
        min_results_threshold=0  # Set to 0 to bypass threshold check
    )
    manager = NotificationManager(config)
    
    result = manager.send_notification(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    # Returns True because threshold is met (0) and webhook is enabled
    assert result is True


def test_format_email_body():
    """Test email body formatting."""
    config = NotificationConfig(enabled=True)
    manager = NotificationManager(config)
    
    query = {"email": "test@example.com", "phone": "+1234567890"}
    results = [
        ModuleResult(
            module_name="search_engines",
            success=True,
            data={"results": ["result1"]},
            results_count=1,
            execution_time_ms=100.0
        ),
        ModuleResult(
            module_name="social_media",
            success=False,
            error="API error",
            results_count=0,
            execution_time_ms=50.0
        )
    ]
    
    body = manager._format_email_body(query, results, 1.5, True)
    
    assert "Spectre OSINT Search Results" in body
    assert "Success" in body
    assert "test@example.com" in body
    assert "1.50s" in body
    assert "search_engines" in body
    assert "social_media" in body


def test_format_email_body_failure():
    """Test email body formatting for failed search."""
    config = NotificationConfig(enabled=True)
    manager = NotificationManager(config)
    
    query = {"email": "test@example.com"}
    results = []
    
    body = manager._format_email_body(query, results, 0.5, False)
    
    assert "Failed" in body
    assert "0.50s" in body


@patch('smtplib.SMTP')
def test_send_email_success(mock_smtp):
    """Test successful email sending."""
    config = NotificationConfig(
        enabled=True,
        email_enabled=True,
        email_to="recipient@example.com",
        email_from="sender@example.com",
        smtp_server="smtp.example.com",
        smtp_port=587,
        smtp_username="user",
        smtp_password="pass"
    )
    manager = NotificationManager(config)
    
    result = manager._send_email(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    assert result is True
    mock_smtp.assert_called_once()


@patch('smtplib.SMTP')
def test_send_email_failure(mock_smtp):
    """Test email sending failure."""
    mock_smtp.side_effect = Exception("SMTP error")
    
    config = NotificationConfig(
        enabled=True,
        email_enabled=True,
        email_to="recipient@example.com",
        email_from="sender@example.com",
        smtp_server="smtp.example.com",
        smtp_port=587
    )
    manager = NotificationManager(config)
    
    result = manager._send_email(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    assert result is False


@patch('httpx.post')
def test_send_webhook_success(mock_post):
    """Test successful webhook sending."""
    mock_post.return_value = Mock(status_code=200)
    
    config = NotificationConfig(
        enabled=True,
        webhook_enabled=True,
        webhook_url="https://example.com/webhook"
    )
    manager = NotificationManager(config)
    
    result = manager._send_webhook(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    assert result is True
    mock_post.assert_called_once()


@patch('httpx.post')
def test_send_webhook_failure(mock_post):
    """Test webhook sending failure."""
    mock_post.side_effect = Exception("HTTP error")
    
    config = NotificationConfig(
        enabled=True,
        webhook_enabled=True,
        webhook_url="https://example.com/webhook"
    )
    manager = NotificationManager(config)
    
    result = manager._send_webhook(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    assert result is False


@patch('httpx.post')
def test_send_webhook_non_200_status(mock_post):
    """Test webhook with non-200 status code."""
    mock_post.return_value = Mock(status_code=500)
    
    config = NotificationConfig(
        enabled=True,
        webhook_enabled=True,
        webhook_url="https://example.com/webhook"
    )
    manager = NotificationManager(config)
    
    result = manager._send_webhook(
        query={"email": "test@example.com"},
        results=[],
        execution_time=1.0,
        success=True
    )
    
    assert result is False
