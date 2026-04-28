"""
SSL/TLS certificate lookup module for Spectre OSINT tool.

This module retrieves SSL/TLS certificate information for domains and IP addresses.
It directly connects to the target server on port 443 to retrieve the certificate,
providing information about:
- Certificate issuer and subject
- Validity period (not before, not after)
- Serial number and version
- Subject Alternative Names (SANs)
- Certificate validity status
- Days until expiration

This is useful for security research, identifying certificate chains, and checking
for expired or soon-to-expire certificates.
"""

import ssl
import socket
from datetime import datetime
from typing import Dict, Optional

from .base import BaseModule, ModuleResult


class SSLCertModule(BaseModule):
    """
    Module for SSL/TLS certificate information lookup.
    
    This module performs direct SSL/TLS handshakes with target servers to
    retrieve their certificates. It does not rely on external APIs, making
    it fast and dependency-free.
    """
    
    name = "ssl_cert"
    description = "SSL/TLS certificate information lookup"
    
    def __init__(self, config: Dict):
        """
        Initialize SSL certificate module.
        
        Args:
            config: Module configuration dictionary containing:
                    - enabled: Whether the module is enabled
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for SSL certificate information.
        
        This method attempts to establish an SSL/TLS connection to the target
        and retrieve the certificate presented by the server.
        
        Args:
            query: Search query dictionary containing:
                   - domain: Domain name to check (preferred)
                   - ip: IP address to check (alternative)
        
        Returns:
            ModuleResult with SSL certificate details or error information
        """
        # Accept either domain or IP address
        domain = query.get("domain") or query.get("ip")
        
        if not domain:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error="No domain or IP provided in query",
                results_count=0,
                execution_time_ms=0.0,
            )
        
        try:
            # Retrieve SSL certificate from the target
            cert_info = self._get_ssl_cert(domain)
            
            if cert_info:
                return ModuleResult(
                    module_name=self.name,
                    success=True,
                    data=cert_info,
                    results_count=1,
                    execution_time_ms=0.0,
                )
            else:
                return ModuleResult(
                    module_name=self.name,
                    success=False,
                    error="Could not retrieve SSL certificate (server may not support SSL/TLS)",
                    results_count=0,
                    execution_time_ms=0.0,
                )
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    def _get_ssl_cert(self, hostname: str) -> Optional[Dict]:
        """
        Retrieve and parse SSL certificate for a hostname.
        
        This method establishes a TCP connection to port 443, performs an SSL/TLS
        handshake, and extracts the certificate presented by the server.
        
        Args:
            hostname: The domain name or IP address to connect to
        
        Returns:
            Dictionary containing parsed certificate information, or None if failed
        """
        try:
            # Create default SSL context (verifies certificates)
            context = ssl.create_default_context()
            
            # Establish TCP connection to port 443 (HTTPS)
            with socket.create_connection((hostname, 443), timeout=10) as sock:
                # Wrap socket with SSL/TLS
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    # Get the peer's certificate
                    cert = ssock.getpeercert()
                    
                    if not cert:
                        return None
                    
                    # Parse certificate fields into a structured format
                    result = {
                        "hostname": hostname,
                        "subject": self._parse_dn(cert.get("subject")),
                        "issuer": self._parse_dn(cert.get("issuer")),
                        "version": cert.get("version"),
                        "serial_number": cert.get("serialNumber"),
                        "not_before": cert.get("notBefore"),
                        "not_after": cert.get("notAfter"),
                        "signature_algorithm": cert.get("signatureAlgorithm"),
                        "san": cert.get("subjectAltName", []),
                    }
                    
                    # Validate certificate dates and calculate expiry
                    not_before = datetime.strptime(cert.get("notBefore"), "%b %d %H:%M:%S %Y %Z")
                    not_after = datetime.strptime(cert.get("notAfter"), "%b %d %H:%M:%S %Y %Z")
                    now = datetime.utcnow()
                    
                    # Check if current time is within validity period
                    result["is_valid"] = not_before <= now <= not_after
                    # Calculate days until certificate expires
                    result["days_until_expiry"] = (not_after - now).days
                    
                    return result
        except Exception:
            # Return None for any connection or parsing errors
            return None
    
    def _parse_dn(self, dn: list) -> Dict:
        """
        Parse X.509 Distinguished Name (DN) into a dictionary.
        
        DNs are returned as a list of tuples like [('CN', 'example.com'), ('O', 'Company')].
        This method converts them to a dictionary for easier access.
        
        Args:
            dn: Distinguished name list from certificate
        
        Returns:
            Dictionary mapping DN attributes to their values
        """
        result = {}
        for item in dn:
            for key, value in item:
                result[key] = value
        return result
