"""
CVE/Vulnerability lookup module for Spectre OSINT tool.

This module provides information about Common Vulnerabilities and Exposures (CVEs)
and security vulnerabilities using the NIST National Vulnerability Database (NVD) API.
It supports:
- Looking up specific CVEs by ID (e.g., CVE-2023-1234)
- Searching for vulnerabilities by software name

This is useful for:
- Security research and vulnerability assessment
- Checking if systems are affected by known vulnerabilities
- Understanding the severity and impact of security issues
"""

import httpx
from typing import Dict, Optional

from .base import BaseModule, ModuleResult


class CVELookupModule(BaseModule):
    """
    Module for CVE and security vulnerability lookup.
    
    This module queries the NIST NVD API to retrieve detailed information
    about security vulnerabilities including CVSS scores, descriptions,
    and publication dates.
    """
    
    name = "cve_lookup"
    description = "CVE and security vulnerability lookup"
    
    def __init__(self, config: Dict):
        """
        Initialize CVE lookup module.
        
        Args:
            config: Module configuration dictionary containing:
                    - enabled: Whether the module is enabled
                    - api_key: Optional NVD API key for higher rate limits
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
        self.api_key = config.get("api_key")
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for CVE information.
        
        This method routes the request based on whether a specific CVE ID
        or a software name is provided.
        
        Args:
            query: Search query dictionary containing:
                   - cve_id: Specific CVE ID to look up (e.g., CVE-2023-1234)
                   - software: Software name to search for vulnerabilities
        
        Returns:
            ModuleResult with CVE information or error
        """
        cve_id = query.get("cve_id")
        software = query.get("software")
        
        if not cve_id and not software:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error="No CVE ID or software name provided in query",
                results_count=0,
                execution_time_ms=0.0,
            )
        
        try:
            if cve_id:
                return await self._search_by_cve_id(cve_id)
            elif software:
                return await self._search_by_software(software)
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    async def _search_by_cve_id(self, cve_id: str) -> ModuleResult:
        """
        Search for a specific CVE by ID using NVD API.
        
        This method retrieves detailed information about a single vulnerability
        including CVSS scores, severity ratings, and descriptions.
        
        Args:
            cve_id: The CVE ID to look up (with or without CVE- prefix)
        
        Returns:
            ModuleResult with detailed CVE information
        """
        try:
            # Normalize CVE ID format to CVE-YYYY-NNNN
            if not cve_id.upper().startswith("CVE-"):
                cve_id = f"CVE-{cve_id}"
            
            async with httpx.AsyncClient(timeout=15.0) as client:
                url = f"https://services.nvd.nist.gov/rest/json/cves/2.0"
                params = {"cveId": cve_id.upper()}
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get("totalResults", 0) > 0:
                        cve_data = data["vulnerabilities"][0]["cve"]
                        
                        # Extract CVSS score and severity (version 3.1 preferred)
                        metrics = cve_data.get("metrics", {})
                        cvss_score = None
                        cvss_severity = None
                        
                        if "cvssMetricV31" in metrics:
                            cvss_data = metrics["cvssMetricV31"][0]["cvssData"]
                            cvss_score = cvss_data.get("baseScore")
                            cvss_severity = cvss_data.get("baseSeverity")
                        elif "cvssMetricV2" in metrics:
                            cvss_data = metrics["cvssMetricV2"][0]["cvssData"]
                            cvss_score = cvss_data.get("baseScore")
                        
                        # Extract English description
                        descriptions = cve_data.get("descriptions", [])
                        description = ""
                        for desc in descriptions:
                            if desc.get("lang") == "en":
                                description = desc.get("value")
                                break
                        
                        result = {
                            "cve_id": cve_id.upper(),
                            "description": description,
                            "cvss_score": cvss_score,
                            "cvss_severity": cvss_severity,
                            "published": cve_data.get("published"),
                            "modified": cve_data.get("lastModified"),
                            "status": cve_data.get("vulnStatus"),
                        }
                        
                        return ModuleResult(
                            module_name=self.name,
                            success=True,
                            data=result,
                            results_count=1,
                            execution_time_ms=0.0,
                        )
                    else:
                        return ModuleResult(
                            module_name=self.name,
                            success=False,
                            error="CVE not found in NVD database",
                            results_count=0,
                            execution_time_ms=0.0,
                        )
                else:
                    return ModuleResult(
                        module_name=self.name,
                        success=False,
                        error=f"API returned status {response.status_code}",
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
    
    async def _search_by_software(self, software: str) -> ModuleResult:
        """
        Search for CVEs by software name using NVD API.
        
        This method performs a keyword search to find all vulnerabilities
        related to a specific software product. Results are limited to 10
        to avoid overwhelming responses.
        
        Args:
            software: Software name to search for (e.g., "Apache", "OpenSSL")
        
        Returns:
            ModuleResult with list of related CVEs
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                url = f"https://services.nvd.nist.gov/rest/json/cves/2.0"
                params = {"keywordSearch": software}
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    results = []
                    # Limit to 10 results to avoid overwhelming output
                    for item in data.get("vulnerabilities", [])[:10]:
                        cve_data = item["cve"]
                        cve_id = cve_data.get("id")
                        
                        # Extract CVSS score
                        metrics = cve_data.get("metrics", {})
                        cvss_score = None
                        
                        if "cvssMetricV31" in metrics:
                            cvss_score = metrics["cvssMetricV31"][0]["cvssData"].get("baseScore")
                        elif "cvssMetricV2" in metrics:
                            cvss_score = metrics["cvssMetricV2"][0]["cvssData"].get("baseScore")
                        
                        # Extract English description
                        descriptions = cve_data.get("descriptions", [])
                        description = ""
                        for desc in descriptions:
                            if desc.get("lang") == "en":
                                description = desc.get("value")
                                break
                        
                        # Truncate description for readability
                        truncated_desc = description[:200] + "..." if len(description) > 200 else description
                        
                        results.append({
                            "cve_id": cve_id,
                            "description": truncated_desc,
                            "cvss_score": cvss_score,
                            "published": cve_data.get("published"),
                        })
                    
                    return ModuleResult(
                        module_name=self.name,
                        success=True,
                        data={
                            "software": software,
                            "cves": results,
                            "total_found": data.get("totalResults", 0),
                        },
                        results_count=len(results),
                        execution_time_ms=0.0,
                    )
                else:
                    return ModuleResult(
                        module_name=self.name,
                        success=False,
                        error=f"API returned status {response.status_code}",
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
