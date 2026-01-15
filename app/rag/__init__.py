# src/tools/rag/__init__.py
"""RAG (Retrieval-Augmented Generation) tools for knowledge retrieval and query processing."""

from .types import QueryParam, DatabaseConfig

__all__ = [
    "QueryParam",
    "DatabaseConfig",
]

# Lazy imports to avoid importing heavy dependencies unless needed
def get_query_function():
    """Get the query function (lazy import to avoid dependency issues)."""
    from .tool import query
    return query

def get_tool_registry():
    """Get the tool registry (lazy import to avoid dependency issues)."""
    from .tool import TOOL_REGISTRY
    return TOOL_REGISTRY

def get_invoke_tool():
    """Get the invoke_tool function (lazy import to avoid dependency issues)."""
    from .tool import invoke_tool
    return invoke_tool

def get_tool_specs():
    """Get the tool specifications (lazy import to avoid dependency issues)."""
    from .tool import get_tool_specs
    return get_tool_specs