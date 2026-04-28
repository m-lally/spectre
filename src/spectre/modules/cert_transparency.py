"""
Certificate Transparency OSINT module.

Monitors SSL/TLS certificates and Certificate Transparency logs for domain intelligence,
subdomain enumeration, and infrastructure mapping. Certificate transparency logs provide
a public record of all certificates issued by trusted certificate authorities.

Supported Sources:
- crt.sh: Free certificate transparency log search (no API key required)
- Censys: Certificate monitoring and internet asset discovery
- CertSpotter: Certificate transparency monitoring with free tier
- Facebook CT: Facebook's certificate transparency logs

Use Cases:
- Subdomain enumeration and discovery
- Infrastructure mapping
- Certificate lifecycle monitoring
- Historical SSL/TLS data analysis
"""

import time
from typing import Any, Dict, List, Optional

from .base import BaseModule, ModuleResult


class CertTransparencyModule(BaseModule):
    """Module for certificate transparency log monitoring."""
    
    @property
    def name(self) -> str:
        return "cert_transparency"
    
    @property
    def description(self) -> str:
        return "Certificate transparency logs (crt.sh, Censys, CertSpotter, Facebook CT)"
    
    async def search(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> ModuleResult:
        """
        Search certificate transparency logs.
        
        Args:
            email: Optional email address (extract domain)
            phone: Optional phone number (not used)
            name: Optional name (not used)
            
        Returns:
            ModuleResult with certificate transparency data
        """
        start_time = time.time()
        results = {}
        total_results = 0
        
        # Extract domain from email
        domain = None
        if email and "@" in email:
            domain = email.split("@")[1]
        
        if not domain:
            return ModuleResult(
                module_name=self.name,
                success=True,
                data={"message": "No domain found to lookup"},
                results_count=0,
                execution_time_ms=0,
            )
        
        # Check crt.sh (free, no API key required)
        crtsh_results = await self._check_crtsh(domain)
        if crtsh_results:
            results["crtsh"] = crtsh_results
            total_results += len(crtsh_results.get("certificates", []))
        
        # Check Censys (requires API key)
        if self.has_required_api_key("censys_id") and self.has_required_api_key("censys_secret"):
            censys_results = await self._check_censys(domain)
            if censys_results:
                results["censys"] = censys_results
                total_results += censys_results.get("total_certs", 0)
        
        # Check CertSpotter (free tier available)
        if self.has_required_api_key("certspotter"):
            certspotter_results = await self._check_certspotter(domain)
            if certspotter_results:
                results["certspotter"] = certspotter_results
                total_results += len(certspotter_results.get("certificates", []))
        
        # Check Facebook CT (free)
        fbct_results = await self._check_facebook_ct(domain)
        if fbct_results:
            results["facebook_ct"] = fbct_results
            total_results += len(fbct_results.get("entries", []))
        
        execution_time = (time.time() - start_time) * 1000
        
        return ModuleResult(
            module_name=self.name,
            success=True,
            data=results,
            results_count=total_results,
            execution_time_ms=execution_time,
        )
    
    async def _check_crtsh(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check crt.sh for certificates (free, no API key)."""
        try:
            # crt.sh provides a free JSON API
            response = await self.client.get(
                f"https://crt.sh/?q={domain}&output=json",
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                certificates = []
                
                for cert in data:
                    certificates.append({
                        "id": cert.get("id"),
                        "issuer": cert.get("issuer_name"),
                        "common_name": cert.get("common_name"),
                        "name_value": cert.get("name_value"),
                        "not_before": cert.get("not_before"),
                        "not_after": cert.get("not_after"),
                        "serial_number": cert.get("serial_number"),
                    })
                
                # Extract unique subdomains
                subdomains = set()
                for cert in data:
                    name_value = cert.get("name_value", "")
                    if name_value and name_value != domain:
                        subdomains.add(name_value)
                
                return {
                    "certificates": certificates,
                    "count": len(certificates),
                    "subdomains": list(subdomains),
                    "subdomain_count": len(subdomains),
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_censys(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check Censys for certificates."""
        try:
            import base64
            
            api_id = self.api_keys["censys_id"]
            api_secret = self.api_keys["censys_secret"]
            
            # Censys uses basic auth
            credentials = base64.b64encode(f"{api_id}:{api_secret}".encode()).decode()
            headers = {"Authorization": f"Basic {credentials}"}
            
            response = await self.client.get(
                "https://search.censys.io/api/v2/certificates/search",
                headers=headers,
                params={"q": f"names:{domain}", "per_page": 100}
            )
            
            if response.status_code == 200:
                data = response.json()
                hits = data.get("result", {}).get("hits", [])
                
                certificates = []
                for hit in hits:
                    certificates.append({
                        "fingerprint": hit.get("fingerprint_sha256"),
                        "names": hit.get("names", []),
                        "parsed": hit.get("parsed", {}),
                    })
                
                return {
                    "certificates": certificates,
                    "total_certs": len(certificates),
                    "query": domain,
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_certspotter(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check CertSpotter for certificates."""
        try:
            api_key = self.api_keys["certspotter"]
            
            response = await self.client.get(
                "https://api.certspotter.com/v1/issuances",
                headers={"Authorization": f"Bearer {api_key}"},
                params={
                    "domain": domain,
                    "include_subdomains": "true",
                    "expand": "dns_names,issuer"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                certificates = []
                
                for cert in data:
                    certificates.append({
                        "id": cert.get("id"),
                        "dns_names": cert.get("dns_names", []),
                        "issuer": cert.get("issuer", {}),
                        "not_before": cert.get("not_before"),
                        "not_after": cert.get("not_after"),
                        "cert_der": cert.get("cert_der"),
                    })
                
                return {
                    "certificates": certificates,
                    "count": len(certificates),
                    "domain": domain,
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_facebook_ct(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check Facebook Certificate Transparency (free)."""
        try:
            # Facebook CT API for certificate transparency
            response = await self.client.get(
                f"https://graph.facebook.com/certificates",
                params={"query": domain, "fields": "domains,issuer,serial_number"},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                entries = data.get("data", [])
                
                certificates = []
                for entry in entries:
                    certificates.append({
                        "domains": entry.get("domains", []),
                        "issuer": entry.get("issuer"),
                        "serial_number": entry.get("serial_number"),
                    })
                
                return {
                    "entries": certificates,
                    "count": len(certificates),
                }
            elif response.status_code == 400:
                # Facebook CT may require authentication
                return {
                    "message": "Facebook CT requires authentication",
                    "entries": [],
                    "count": 0
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
