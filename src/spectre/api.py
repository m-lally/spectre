"""
FastAPI REST API for Spectre OSINT tool.

This module provides a REST API interface for Spectre, allowing programmatic
access to OSINT search capabilities, history management, cache operations,
and configuration viewing.

Endpoints:
- POST /api/v1/search: Perform OSINT search
- GET /api/v1/history: Get search history
- GET /api/v1/history/{entry_id}: Get specific history entry
- DELETE /api/v1/history: Clear all history
- DELETE /api/v1/history/{entry_id}: Delete specific entry
- GET /api/v1/history/stats: Get history statistics
- GET /api/v1/cache/stats: Get cache statistics
- DELETE /api/v1/cache: Clear all cache
- DELETE /api/v1/cache/{module}: Clear cache for specific module
- GET /api/v1/config: Get current configuration
- GET /: Web UI for interactive searches
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from .config import ConfigManager, SpectreConfig
from .logger import setup_logging
from .modules import get_enabled_modules
from .modules.base import ModuleResult
from .utils.cache import CacheManager
from .utils.formatters import format_results_json
from .utils.history import HistoryManager
from .utils.scoring import DeduplicationEngine, ScoringEngine, get_deduplication_summary, prioritize_by_score


# Request/Response models for API endpoints
class SearchRequest(BaseModel):
    """
    Search request model for OSINT searches.
    
    Accepts various identifier types and configuration options for
    scoring, deduplication, and caching.
    """
    email: Optional[str] = None
    phone: Optional[str] = None
    name: Optional[str] = None
    no_scoring: bool = False
    min_score: Optional[int] = None
    no_deduplication: bool = False
    no_cache: bool = False
    no_history: bool = False


class SearchResponse(BaseModel):
    """
    Search response model containing results and metadata.
    
    Includes the query, timestamp, raw results, summary statistics,
    and optionally scored results and deduplication information.
    """
    query: Dict[str, Optional[str]]
    timestamp: str
    results: Dict
    summary: Dict
    scored_results: Optional[Dict] = None
    deduplication_summary: Optional[Dict] = None


class HistoryEntryResponse(BaseModel):
    """
    History entry response model.
    
    Represents a single search history entry with metadata.
    """
    id: int
    timestamp: str
    query: Dict[str, Optional[str]]
    execution_time: float
    results_count: int
    modules_run: int


class CacheStatsResponse(BaseModel):
    """
    Cache statistics response model.
    
    Provides information about cache size, entry count, and configuration.
    """
    cache_dir: str
    size_bytes: int
    size_mb: float
    entry_count: int
    enabled: bool
    ttl_hours: int


class HistoryStatsResponse(BaseModel):
    """
    History statistics response model.
    
    Provides aggregate statistics about search history.
    """
    history_file: str
    total_entries: int
    max_entries: int
    avg_execution_time: float
    avg_results_count: float
    enabled: bool


# Global configuration instances
config_manager = ConfigManager()
config: SpectreConfig = config_manager.config


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app.
    
    Handles startup and shutdown events for the API server,
    including logging initialization.
    """
    # Startup: Initialize logging
    logger = setup_logging(False)
    logger.info("Starting Spectre API server")
    yield
    # Shutdown: Log shutdown
    logger.info("Shutting down Spectre API server")


# Create FastAPI application with metadata
app = FastAPI(
    title="Spectre OSINT API",
    description="REST API for Spectre OSINT intelligence gathering tool",
    version="1.0.0",
    lifespan=lifespan,
)

# Mount static files directory for web UI assets
static_dir = Path(__file__).parent.parent.parent / "web"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/", response_class=HTMLResponse)
async def web_ui():
    """
    Serve the web UI for interactive OSINT searches.
    
    Returns an HTML page with a simple form for performing searches
    and viewing history/cache statistics.
    """
    html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Spectre OSINT</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            color: #555;
            font-weight: 500;
        }
        input {
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 8px;
            font-size: 14px;
        }
        input:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            transition: transform 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
        }
        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        .results {
            margin-top: 30px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
            display: none;
        }
        .results.show {
            display: block;
        }
        pre {
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 8px;
            overflow-x: auto;
            font-size: 12px;
        }
        .tabs {
            display: flex;
            margin-bottom: 20px;
            border-bottom: 2px solid #eee;
        }
        .tab {
            padding: 10px 20px;
            cursor: pointer;
            color: #666;
            border-bottom: 2px solid transparent;
            margin-bottom: -2px;
        }
        .tab.active {
            color: #667eea;
            border-bottom-color: #667eea;
        }
        .tab-content {
            display: none;
        }
        .tab-content.active {
            display: block;
        }
        .loading {
            text-align: center;
            padding: 20px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Spectre OSINT</h1>
        <p class="subtitle">Open Source Intelligence Gathering Tool</p>
        
        <div class="tabs">
            <div class="tab active" onclick="showTab('search')">Search</div>
            <div class="tab" onclick="showTab('history')">History</div>
            <div class="tab" onclick="showTab('cache')">Cache</div>
        </div>
        
        <div id="search-tab" class="tab-content active">
            <div class="form-group">
                <label>Email</label>
                <input type="email" id="email" placeholder="test@example.com">
            </div>
            <div class="form-group">
                <label>Phone</label>
                <input type="tel" id="phone" placeholder="+1234567890">
            </div>
            <div class="form-group">
                <label>Name</label>
                <input type="text" id="name" placeholder="John Doe">
            </div>
            <button onclick="performSearch()" id="search-btn">Search</button>
            
            <div class="results" id="results">
                <h3>Results</h3>
                <pre id="results-content"></pre>
            </div>
        </div>
        
        <div id="history-tab" class="tab-content">
            <button onclick="loadHistory()">Load History</button>
            <div class="results" id="history-results">
                <h3>History</h3>
                <pre id="history-content"></pre>
            </div>
        </div>
        
        <div id="cache-tab" class="tab-content">
            <button onclick="loadCacheStats()">Load Cache Stats</button>
            <button onclick="clearCache()" style="margin-left: 10px; background: #dc3545;">Clear Cache</button>
            <div class="results" id="cache-results">
                <h3>Cache Statistics</h3>
                <pre id="cache-content"></pre>
            </div>
        </div>
    </div>
    
    <script>
        function showTab(tabName) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            document.querySelector(`.tab[onclick="showTab('${tabName}')"]`).classList.add('active');
            document.getElementById(`${tabName}-tab`).classList.add('active');
        }
        
        async function performSearch() {
            const email = document.getElementById('email').value;
            const phone = document.getElementById('phone').value;
            const name = document.getElementById('name').value;
            
            if (!email && !phone && !name) {
                alert('Please enter at least one search parameter');
                return;
            }
            
            const btn = document.getElementById('search-btn');
            btn.disabled = true;
            btn.textContent = 'Searching...';
            
            try {
                const response = await fetch('/api/v1/search', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, phone, name })
                });
                
                const data = await response.json();
                document.getElementById('results-content').textContent = JSON.stringify(data, null, 2);
                document.getElementById('results').classList.add('show');
            } catch (error) {
                document.getElementById('results-content').textContent = 'Error: ' + error.message;
                document.getElementById('results').classList.add('show');
            }
            
            btn.disabled = false;
            btn.textContent = 'Search';
        }
        
        async function loadHistory() {
            try {
                const response = await fetch('/api/v1/history?limit=10');
                const data = await response.json();
                document.getElementById('history-content').textContent = JSON.stringify(data, null, 2);
                document.getElementById('history-results').classList.add('show');
            } catch (error) {
                document.getElementById('history-content').textContent = 'Error: ' + error.message;
                document.getElementById('history-results').classList.add('show');
            }
        }
        
        async function loadCacheStats() {
            try {
                const response = await fetch('/api/v1/cache/stats');
                const data = await response.json();
                document.getElementById('cache-content').textContent = JSON.stringify(data, null, 2);
                document.getElementById('cache-results').classList.add('show');
            } catch (error) {
                document.getElementById('cache-content').textContent = 'Error: ' + error.message;
                document.getElementById('cache-results').classList.add('show');
            }
        }
        
        async function clearCache() {
            if (!confirm('Are you sure you want to clear the cache?')) return;
            
            try {
                await fetch('/api/v1/cache', { method: 'DELETE' });
                alert('Cache cleared successfully');
                loadCacheStats();
            } catch (error) {
                alert('Error clearing cache: ' + error.message);
            }
        }
    </script>
</body>
</html>
"""
    return html_content


@app.post("/api/v1/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Perform OSINT search via REST API.
    
    This endpoint accepts email, phone, or name as search parameters and
    queries all enabled OSINT modules. Results are cached and saved to history.
    
    Args:
        request: SearchRequest containing identifiers and configuration options
    
    Returns:
        SearchResponse with results, summary, and optional scoring/deduplication data
    
    Raises:
        HTTPException: If validation fails or search encounters errors
    """
    from .validators import validate_all_inputs
    
    # Validate all input identifiers
    validation = validate_all_inputs(request.email, request.phone, request.name)
    
    # Check if at least one valid identifier was provided
    if not validation["overall"]["valid"]:
        raise HTTPException(status_code=400, detail=validation["overall"]["error"])
    
    # Check individual field validations
    for field in ["email", "phone", "name"]:
        if validation[field]["error"]:
            raise HTTPException(status_code=400, detail=f"{field}: {validation[field]['error']}")
    
    # Build query with normalized values
    query = {
        "email": validation["email"]["normalized"],
        "phone": validation["phone"]["normalized"],
        "name": validation["name"]["normalized"],
    }
    
    # Override scoring configuration with request options
    scoring_config = config.scoring
    if request.no_scoring:
        scoring_config.enabled = False
    if request.min_score is not None:
        scoring_config.min_score_threshold = request.min_score
    if request.no_deduplication:
        scoring_config.enable_deduplication = False
    
    # Override cache configuration with request options
    cache_config = config.cache
    if request.no_cache:
        cache_config.enabled = False
    
    # Initialize cache and history managers
    cache_manager = CacheManager(cache_config)
    history_manager = HistoryManager(config.history)
    
    # Get enabled modules and run searches
    enabled_modules = get_enabled_modules(config)
    results = []
    
    for module in enabled_modules:
        # Check cache first to avoid redundant API calls
        cached_result = cache_manager.get(query, module.name)
        if cached_result:
            results.append(ModuleResult(
                module_name=module.name,
                success=True,
                data=cached_result,
                results_count=len(cached_result) if isinstance(cached_result, list) else 1,
                execution_time_ms=0.0,
            ))
            continue
        
        # Run module search if not cached
        try:
            result = await module.search(query)
            results.append(result)
            
            # Cache successful results for future use
            if result.success and result.data:
                cache_manager.set(query, module.name, result.data)
        except Exception as e:
            results.append(ModuleResult(
                module_name=module.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            ))
    
    # Save search to history (unless disabled)
    if not request.no_history:
        history_manager.add_entry(
            query=query,
            execution_time=sum(r.execution_time_ms for r in results) / 1000,
            results_count=sum(r.results_count for r in results),
            modules_run=len(results),
        )
    
    cache_manager.close()
    
    # Format results for output
    execution_time = sum(r.execution_time_ms for r in results) / 1000
    output = format_results_json(query, results, execution_time, scoring_config)
    
    import json
    return json.loads(output)


@app.get("/api/v1/history", response_model=List[HistoryEntryResponse])
async def get_history(limit: int = Query(20, ge=1, le=100)):
    """
    Get search history entries.
    
    Returns recent search history entries, limited by the limit parameter.
    
    Args:
        limit: Maximum number of entries to return (1-100, default 20)
    
    Returns:
        List of history entries with metadata
    """
    history_manager = HistoryManager(config.history)
    entries = history_manager.get_entries(limit)
    history_manager.history_file.unlink(missing_ok=True)
    return entries


@app.get("/api/v1/history/{entry_id}", response_model=HistoryEntryResponse)
async def get_history_entry(entry_id: int):
    """
    Get specific history entry by ID.
    
    Retrieves a single history entry by its unique identifier.
    
    Args:
        entry_id: Unique ID of the history entry
    
    Returns:
        History entry details
    
    Raises:
        HTTPException: If entry not found (404)
    """
    history_manager = HistoryManager(config.history)
    entry = history_manager.get_entry(entry_id)
    history_manager.history_file.unlink(missing_ok=True)
    
    if not entry:
        raise HTTPException(status_code=404, detail="History entry not found")
    
    return entry


@app.delete("/api/v1/history")
async def clear_history():
    """
    Clear all search history.
    
    Deletes all entries from the search history database.
    
    Returns:
        Confirmation message
    """
    history_manager = HistoryManager(config.history)
    history_manager.clear()
    history_manager.history_file.unlink(missing_ok=True)
    return {"message": "History cleared"}


@app.delete("/api/v1/history/{entry_id}")
async def delete_history_entry(entry_id: int):
    """
    Delete specific history entry by ID.
    
    Removes a single history entry from the database.
    
    Args:
        entry_id: Unique ID of the history entry to delete
    
    Returns:
        Confirmation message
    
    Raises:
        HTTPException: If entry not found (404)
    """
    history_manager = HistoryManager(config.history)
    deleted = history_manager.delete_entry(entry_id)
    history_manager.history_file.unlink(missing_ok=True)
    
    if not deleted:
        raise HTTPException(status_code=404, detail="History entry not found")
    
    return {"message": f"History entry {entry_id} deleted"}


@app.get("/api/v1/history/stats", response_model=HistoryStatsResponse)
async def get_history_stats():
    """
    Get search history statistics.
    
    Returns aggregate statistics about search history including
    total entries, average execution time, and average results count.
    
    Returns:
        History statistics
    """
    history_manager = HistoryManager(config.history)
    stats = history_manager.get_stats()
    history_manager.history_file.unlink(missing_ok=True)
    return stats


@app.get("/api/v1/cache/stats", response_model=CacheStatsResponse)
async def get_cache_stats():
    """
    Get cache statistics.
    
    Returns information about cache size, entry count, and configuration.
    
    Returns:
        Cache statistics
    """
    cache_manager = CacheManager(config.cache)
    stats = cache_manager.get_stats()
    cache_manager.close()
    return stats


@app.delete("/api/v1/cache")
async def clear_cache():
    """
    Clear all cache entries.
    
    Deletes all cached results from the cache database.
    
    Returns:
        Confirmation message
    """
    cache_manager = CacheManager(config.cache)
    cache_manager.clear()
    cache_manager.close()
    return {"message": "Cache cleared"}


@app.delete("/api/v1/cache/{module}")
async def clear_cache_module(module: str):
    """
    Clear cache for a specific module.
    
    Deletes cached results only for the specified module.
    
    Args:
        module: Name of the module to clear cache for
    
    Returns:
        Confirmation message
    """
    cache_manager = CacheManager(config.cache)
    cache_manager.clear_module(module)
    cache_manager.close()
    return {"message": f"Cache cleared for module: {module}"}


@app.get("/api/v1/config")
async def get_config():
    """
    Get current configuration (without sensitive data).
    
    Returns the current configuration excluding API keys and other
    sensitive information.
    
    Returns:
        Configuration dictionary with modules, output, scoring, cache, and history settings
    """
    return {
        "modules": config.modules.model_dump(),
        "output": config.output.model_dump(),
        "scoring": config.scoring.model_dump(),
        "cache": config.cache.model_dump(),
        "history": config.history.model_dump(),
    }


def run_api(host: str = "0.0.0.0", port: int = 8000):
    """
    Run the FastAPI server.
    
    Starts the uvicorn server to serve the REST API.
    
    Args:
        host: Host address to bind to (default: 0.0.0.0 for all interfaces)
        port: Port to bind to (default: 8000)
    """
    import uvicorn
    
    uvicorn.run(app, host=host, port=port)
