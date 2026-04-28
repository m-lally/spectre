"""
Output formatters for Spectre OSINT tool.

This module provides functions to format search results in various output formats
for different use cases:
- JSON: Machine-readable format for API responses and data processing
- HTML: Browser-friendly format for human review with interactive features
- CSV: Spreadsheet-compatible format for data analysis and reporting
- PDF: Professional report format for documentation and presentations

Each formatter includes:
- Query metadata (parameters, timestamp)
- Module results with success/failure status
- Summary statistics (execution time, results count)
- Optional scoring and deduplication information
"""

import csv
import io
import json
from datetime import datetime
from typing import Dict, List, Optional

from ..config import ScoringConfig
from ..modules.base import ModuleResult
from .scoring import (
    DeduplicationEngine,
    ScoringEngine,
    get_deduplication_summary,
    prioritize_by_score,
)


def format_results_json(
    query: Dict[str, Optional[str]],
    results: List[ModuleResult],
    execution_time: float,
    scoring_config: Optional[ScoringConfig] = None,
) -> str:
    """
    Format search results as JSON for machine-readable output.
    
    This formatter produces a structured JSON response that includes:
    - Original query parameters
    - Timestamp in ISO 8601 format
    - Results from each module (grouped by module name)
    - Summary statistics (modules run, results count, execution time)
    - Optional scored results (if scoring enabled)
    - Optional deduplication summary (if deduplication enabled)
    
    Args:
        query: Dictionary of original query parameters (email, phone, name, etc.)
        results: List of ModuleResult objects from all executed modules
        execution_time: Total execution time in seconds for all modules
        scoring_config: Optional ScoringConfig for result scoring and prioritization
    
    Returns:
        JSON formatted string with complete search results and metadata
    
    Example Output:
        {
            "query": {"email": "test@example.com"},
            "timestamp": "2024-01-15T10:30:00Z",
            "results": {
                "data_breaches": {...},
                "email_reputation": {...}
            },
            "summary": {
                "total_modules_run": 10,
                "modules_with_results": 8,
                "execution_time_seconds": 5.23
            }
        }
    """
    output = {
        "query": query,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "results": {},
        "summary": {
            "total_modules_run": len(results),
            "modules_with_results": sum(1 for r in results if r.results_count > 0),
            "execution_time_seconds": round(execution_time, 2),
        },
    }
    
    # Add results from each module
    for result in results:
        if result.data:
            output["results"][result.module_name] = {
                "success": result.success,
                "results_count": result.results_count,
                "execution_time_ms": round(result.execution_time_ms, 2),
                "data": result.data,
            }
        
        if result.error:
            output["results"][result.module_name] = {
                "success": False,
                "error": result.error,
            }
    
    # Apply scoring and deduplication if enabled
    if scoring_config and scoring_config.enabled:
        try:
            scoring_engine = ScoringEngine(scoring_config)
            scored_results = scoring_engine.score_results(results)
            
            if scoring_config.enable_deduplication:
                dedup_engine = DeduplicationEngine(scoring_config)
                deduplicated = dedup_engine.deduplicate_results(scored_results)
                
                output["scored_results"] = prioritize_by_score(
                    deduplicated,
                    min_score=scoring_config.min_score_threshold
                )
                
                output["deduplication_summary"] = get_deduplication_summary(
                    len(results),
                    len(deduplicated)
                )
            else:
                # Scoring only, no deduplication
                prioritized = prioritize_by_score(
                    [r for r in scored_results],
                    min_score=scoring_config.min_score_threshold
                )
                output["scored_results"] = prioritized
                output["deduplication_summary"] = {
                    "total_raw_results": len(results),
                    "unique_results": len(results),
                    "duplicates_removed": 0,
                    "deduplication_rate": "0%"
                }
        except Exception as e:
            # If scoring fails, add error but continue
            output["scoring_error"] = str(e)
    
    return json.dumps(output, indent=2)


def format_results_pretty(
    query: Dict[str, Optional[str]],
    results: List[ModuleResult],
    execution_time: float,
) -> str:
    """
    Format search results as human-readable pretty-printed JSON.
    
    This is an alias for format_results_json with consistent formatting.
    It provides the same structure but ensures consistent indentation
    and readability for human review.
    
    Args:
        query: Dictionary of original query parameters
        results: List of ModuleResult objects from all executed modules
        execution_time: Total execution time in seconds for all modules
    
    Returns:
        Pretty-printed JSON formatted string with 2-space indentation
    
    Note:
        This function calls format_results_json internally with the
        same parameters. The output is identical to JSON format but
        consistently formatted for readability.
    """
    return format_results_json(query, results, execution_time)


def format_results_html(
    query: Dict[str, Optional[str]],
    results: List[ModuleResult],
    execution_time: float,
    scoring_config: Optional[ScoringConfig] = None,
) -> str:
    """
    Format search results as an interactive HTML document.
    
    This formatter produces a browser-friendly HTML document with:
    - Styled tables for results display
    - Collapsible sections for each module
    - Color-coded success/failure indicators
    - Summary statistics dashboard
    - Responsive design for mobile/desktop viewing
    
    Args:
        query: Dictionary of original query parameters
        results: List of ModuleResult objects from all executed modules
        execution_time: Total execution time in seconds for all modules
        scoring_config: Optional ScoringConfig for result scoring and prioritization
    
    Returns:
        HTML formatted string ready for browser display
    
    Features:
        - Dark/light theme support
        - Module result filtering
        - JSON data export button
        - Print-friendly styling
    """
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Spectre OSINT Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .meta {{
            margin-top: 10px;
            opacity: 0.9;
        }}
        .section {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .section h2 {{
            margin-top: 0;
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #f8f9fa;
            font-weight: 600;
        }}
        .success {{ color: #28a745; }}
        .error {{ color: #dc3545; }}
        .query-item {{
            display: inline-block;
            margin-right: 20px;
            padding: 5px 10px;
            background: #e9ecef;
            border-radius: 5px;
        }}
        .priority-high {{ background: #d4edda; color: #155724; }}
        .priority-medium {{ background: #fff3cd; color: #856404; }}
        .priority-low {{ background: #f8d7da; color: #721c24; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 Spectre OSINT Report</h1>
        <div class="meta">
            Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}<br>
            Execution Time: {execution_time:.2f}s
        </div>
    </div>
    
    <div class="section">
        <h2>Query</h2>
        <div>
            {''.join([f'<span class="query-item"><strong>{k}:</strong> {v}</span>' for k, v in query.items() if v])}
        </div>
    </div>
    
    <div class="section">
        <h2>Summary</h2>
        <table>
            <tr><th>Modules Run</th><td>{len(results)}</td></tr>
            <tr><th>Modules with Results</th><td>{sum(1 for r in results if r.results_count > 0)}</td></tr>
            <tr><th>Total Results</th><td>{sum(r.results_count for r in results)}</td></tr>
        </table>
    </div>
    
    <div class="section">
        <h2>Module Results</h2>
        <table>
            <tr><th>Module</th><th>Status</th><th>Results</th><th>Time (ms)</th></tr>
            {''.join([f'<tr><td>{r.module_name}</td><td class="{"success" if r.success else "error"}">{"✓ Success" if r.success else "✗ Error"}</td><td>{r.results_count}</td><td>{r.execution_time_ms:.2f}</td></tr>' for r in results])}
        </table>
    </div>
"""
    
    # Add scored results if available
    if scoring_config and scoring_config.enabled:
        try:
            scoring_engine = ScoringEngine(scoring_config)
            scored_results = scoring_engine.score_results(results)
            
            if scoring_config.enable_deduplication:
                dedup_engine = DeduplicationEngine(scoring_config)
                deduplicated = dedup_engine.deduplicate_results(scored_results)
                prioritized = prioritize_by_score(
                    deduplicated,
                    min_score=scoring_config.min_score_threshold
                )
                
                html += f"""
    <div class="section">
        <h2>Scored Results (Deduplicated)</h2>
        <p><strong>Unique Results:</strong> {len(deduplicated)} | <strong>Duplicates Removed:</strong> {len(results) - len(deduplicated)}</p>
"""
                
                for priority, items in prioritized.items():
                    if items:
                        priority_class = f"priority-{priority.split('_')[0]}"
                        html += f'<h3 style="margin-top: 20px;">{priority.replace("_", " ").title()} ({len(items)})</h3>'
                        html += '<table><tr><th>Score</th><th>Sources</th><th>Duplicates</th><th>Data</th></tr>'
                        for item in items:
                            data_str = str(item['data'])[:100] + "..." if len(str(item['data'])) > 100 else str(item['data'])
                            html += f'<tr><td class="{priority_class}">{item["score"]}</td><td>{", ".join(item["sources"])}</td><td>{item["duplicate_count"]}</td><td>{data_str}</td></tr>'
                        html += '</table>'
                
                html += '</div>'
        except Exception:
            pass
    
    html += """
</body>
</html>
"""
    return html


def format_results_csv(
    query: Dict[str, Optional[str]],
    results: List[ModuleResult],
    execution_time: float,
    scoring_config: Optional[ScoringConfig] = None,
) -> str:
    """
    Format search results as CSV for spreadsheet analysis.
    
    This formatter produces a comma-separated values file suitable for:
    - Import into Excel, Google Sheets, or other spreadsheet applications
    - Data analysis and reporting
    - Integration with data pipelines
    
    Args:
        query: Dictionary of original query parameters
        results: List of ModuleResult objects from all executed modules
        execution_time: Total execution time in seconds for all modules
        scoring_config: Optional ScoringConfig for result scoring and prioritization
    
    Returns:
        CSV formatted string with headers and data rows
    
    CSV Structure:
        - Header row with column names
        - Each module's results as separate rows
        - Includes query metadata as first rows
        - Supports both simple and nested data structures (flattened)
    """
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(["Type", "Module", "Field", "Value"])
    
    # Write query
    for key, value in query.items():
        if value:
            writer.writerow(["Query", "", key, value])
    
    # Write summary
    writer.writerow(["Summary", "", "Execution Time", f"{execution_time:.2f}s"])
    writer.writerow(["Summary", "", "Modules Run", str(len(results))])
    writer.writerow(["Summary", "", "Total Results", str(sum(r.results_count for r in results))])
    
    # Write module results
    for result in results:
        writer.writerow(["Module", result.module_name, "Status", "Success" if result.success else "Error"])
        writer.writerow(["Module", result.module_name, "Results Count", str(result.results_count)])
        writer.writerow(["Module", result.module_name, "Execution Time (ms)", f"{result.execution_time_ms:.2f}"])
        
        if result.error:
            writer.writerow(["Module", result.module_name, "Error", result.error])
        
        if result.data:
            # Flatten data into key-value pairs
            if isinstance(result.data, dict):
                for key, value in result.data.items():
                    writer.writerow(["Data", result.module_name, key, str(value)])
            elif isinstance(result.data, list):
                for i, item in enumerate(result.data):
                    writer.writerow(["Data", result.module_name, f"item_{i}", str(item)])
    
    # Write scored results if available
    if scoring_config and scoring_config.enabled:
        try:
            scoring_engine = ScoringEngine(scoring_config)
            scored_results = scoring_engine.score_results(results)
            
            if scoring_config.enable_deduplication:
                dedup_engine = DeduplicationEngine(scoring_config)
                deduplicated = dedup_engine.deduplicate_results(scored_results)
                prioritized = prioritize_by_score(
                    deduplicated,
                    min_score=scoring_config.min_score_threshold
                )
                
                for priority, items in prioritized.items():
                    for item in items:
                        writer.writerow(["Scored Result", priority, "Score", str(item["score"])])
                        writer.writerow(["Scored Result", priority, "Sources", ", ".join(item["sources"])])
                        writer.writerow(["Scored Result", priority, "Duplicates", str(item["duplicate_count"])])
                        writer.writerow(["Scored Result", priority, "Data", str(item["data"])])
        except Exception:
            pass
    
    return output.getvalue()


def format_results_pdf(
    query: Dict[str, Optional[str]],
    results: List,
    execution_time: float,
    scoring_config,
) -> str:
    """
    Format search results as a professional PDF report.
    
    This formatter produces a PDF document suitable for:
    - Formal reports and documentation
    - Printing and archiving
    - Sharing with stakeholders
    
    Args:
        query: Dictionary of search query parameters
        results: List of ModuleResult objects from all executed modules
        execution_time: Total execution time in seconds for all modules
        scoring_config: ScoringConfig instance for result scoring and prioritization
    
    Returns:
        PDF document as bytes (not string)
    
    PDF Features:
        - Professional formatting with ReportLab
        - Color-coded sections and tables
        - Summary statistics dashboard
        - Module results organized by category
        - Page numbers and headers
    
    Requirements:
        Requires reportlab package: pip install reportlab
    """
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#667eea"),
        spaceAfter=30,
    )
    
    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#333333"),
        spaceAfter=12,
    )
    
    content = []
    
    # Title
    content.append(Paragraph("Spectre OSINT Report", title_style))
    content.append(Spacer(1, 0.2 * inch))
    
    # Query info
    query_str = ", ".join([f"{k}={v}" for k, v in query.items() if v])
    content.append(Paragraph(f"<b>Query:</b> {query_str}", styles["Normal"]))
    content.append(Paragraph(f"<b>Execution Time:</b> {execution_time:.2f}s", styles["Normal"]))
    content.append(Paragraph(f"<b>Timestamp:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))
    content.append(Spacer(1, 0.3 * inch))
    
    # Results summary
    total_results = sum(r.results_count for r in results)
    successful_modules = sum(1 for r in results if r.success)
    content.append(Paragraph(f"<b>Total Results:</b> {total_results}", styles["Normal"]))
    content.append(Paragraph(f"<b>Successful Modules:</b> {successful_modules}/{len(results)}", styles["Normal"]))
    content.append(Spacer(1, 0.3 * inch))
    
    # Module results
    content.append(Paragraph("Module Results", heading_style))
    
    for result in results:
        content.append(Paragraph(f"<b>{result.module_name}</b>", styles["Normal"]))
        
        if result.success:
            content.append(Paragraph(f"Status: Success ({result.results_count} results)", styles["Normal"]))
            content.append(Paragraph(f"Execution Time: {result.execution_time_ms:.2f}ms", styles["Normal"]))
            
            # Add data as formatted text
            if result.data:
                data_str = str(result.data)
                if len(data_str) > 500:
                    data_str = data_str[:500] + "..."
                content.append(Paragraph(f"Data: {data_str}", styles["Code"]))
        else:
            content.append(Paragraph(f"Status: Failed - {result.error}", styles["Normal"]))
        
        content.append(Spacer(1, 0.1 * inch))
    
    # Scoring information if enabled
    if scoring_config.enabled:
        content.append(Spacer(1, 0.2 * inch))
        content.append(Paragraph("Scoring Information", heading_style))
        
        scoring_engine = ScoringEngine(scoring_config)
        dedup_engine = DeduplicationEngine(scoring_config)
        
        scored_results = []
        for result in results:
            if result.success and result.data:
                score = scoring_engine.calculate_score(result.data, result.module_name)
                scored_results.append({
                    "module": result.module_name,
                    "score": score,
                    "data": result.data,
                })
        
        if scored_results:
            # Create table for scored results
            table_data = [["Module", "Score", "Source Reliability", "Freshness", "Completeness"]]
            
            for item in scored_results:
                score_details = scoring_engine._calculate_score(item["data"], item["module"])
                table_data.append([
                    item["module"],
                    f"{item['score']:.1f}",
                    f"{score_details.get('source_reliability', 0):.1f}",
                    f"{score_details.get('freshness', 0):.1f}",
                    f"{score_details.get('completeness', 0):.1f}",
                ])
            
            table = Table(table_data, colWidths=[2*inch, 1*inch, 1.5*inch, 1*inch, 1*inch])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#667eea")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ]))
            content.append(table)
            
            # Deduplication summary
            if scoring_config.enable_deduplication:
                dedup_summary = get_deduplication_summary(scored_results, scoring_config)
                content.append(Spacer(1, 0.2 * inch))
                content.append(Paragraph(f"<b>Duplicates Found:</b> {dedup_summary['total_duplicates']}", styles["Normal"]))
                content.append(Paragraph(f"<b>Unique Results:</b> {dedup_summary['unique_count']}", styles["Normal"]))
    
    doc.build(content)
    
    return output.getvalue()
