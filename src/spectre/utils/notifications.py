"""
Notification utilities for Spectre OSINT tool.

Supports email and webhook notifications.
"""

import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional

import httpx


class NotificationManager:
    """Manages notifications for search results."""
    
    def __init__(self, config):
        """
        Initialize NotificationManager.
        
        Args:
            config: NotificationConfig instance
        """
        self.config = config
    
    def send_notification(
        self,
        query: Dict[str, Optional[str]],
        results: List,
        execution_time: float,
        success: bool,
    ) -> bool:
        """
        Send notification based on configuration.
        
        Args:
            query: Search query parameters
            results: Search results
            execution_time: Execution time in seconds
            success: Whether search was successful
            
        Returns:
            True if notification sent, False otherwise
        """
        if not self.config.enabled:
            return False
        
        # Check if we should notify based on success/failure
        if success and not self.config.notify_on_success:
            return False
        if not success and not self.config.notify_on_failure:
            return False
        
        # Check minimum results threshold
        if success:
            total_results = sum(r.results_count for r in results)
            if total_results < self.config.min_results_threshold:
                return False
        
        # Send email if enabled
        if self.config.email_enabled:
            self._send_email(query, results, execution_time, success)
        
        # Send webhook if enabled
        if self.config.webhook_enabled:
            self._send_webhook(query, results, execution_time, success)
        
        return True
    
    def _send_email(
        self,
        query: Dict[str, Optional[str]],
        results: List,
        execution_time: float,
        success: bool,
    ) -> bool:
        """
        Send email notification.
        
        Args:
            query: Search query parameters
            results: Search results
            execution_time: Execution time in seconds
            success: Whether search was successful
            
        Returns:
            True if email sent, False otherwise
        """
        if not self.config.email_to:
            return False
        
        try:
            msg = MIMEMultipart()
            msg["From"] = self.config.email_from
            msg["To"] = self.config.email_to
            msg["Subject"] = f"Spectre OSINT Search - {'Success' if success else 'Failed'}"
            
            body = self._format_email_body(query, results, execution_time, success)
            msg.attach(MIMEText(body, "html"))
            
            with smtplib.SMTP(self.config.smtp_server, self.config.smtp_port) as server:
                if self.config.smtp_username and self.config.smtp_password:
                    server.starttls()
                    server.login(self.config.smtp_username, self.config.smtp_password)
                server.send_message(msg)
            
            return True
        except Exception:
            return False
    
    def _format_email_body(
        self,
        query: Dict[str, Optional[str]],
        results: List,
        execution_time: float,
        success: bool,
    ) -> str:
        """Format email body."""
        query_str = ", ".join([f"{k}={v}" for k, v in query.items() if v])
        total_results = sum(r.results_count for r in results)
        
        html = f"""
        <html>
        <body>
            <h2>Spectre OSINT Search Results</h2>
            <p><strong>Status:</strong> {'Success' if success else 'Failed'}</p>
            <p><strong>Query:</strong> {query_str}</p>
            <p><strong>Execution Time:</strong> {execution_time:.2f}s</p>
            <p><strong>Total Results:</strong> {total_results}</p>
            <h3>Module Results:</h3>
            <table border="1">
                <tr><th>Module</th><th>Status</th><th>Results</th></tr>
        """
        
        for result in results:
            html += f"""
                <tr>
                    <td>{result.module_name}</td>
                    <td>{'Success' if result.success else 'Failed'}</td>
                    <td>{result.results_count}</td>
                </tr>
            """
        
        html += """
            </table>
        </body>
        </html>
        """
        return html
    
    def _send_webhook(
        self,
        query: Dict[str, Optional[str]],
        results: List,
        execution_time: float,
        success: bool,
    ) -> bool:
        """
        Send webhook notification.
        
        Args:
            query: Search query parameters
            results: Search results
            execution_time: Execution time in seconds
            success: Whether search was successful
            
        Returns:
            True if webhook sent, False otherwise
        """
        if not self.config.webhook_url:
            return False
        
        try:
            payload = {
                "query": query,
                "success": success,
                "execution_time": execution_time,
                "total_results": sum(r.results_count for r in results),
                "modules": [
                    {
                        "name": r.module_name,
                        "success": r.success,
                        "results_count": r.results_count,
                    }
                    for r in results
                ],
            }
            
            response = httpx.post(
                self.config.webhook_url,
                json=payload,
                timeout=10.0,
            )
            
            return response.status_code == 200
        except Exception:
            return False
