"""
MCP placeholder: This is just a placeholder and does not affect local import execution.
In the future, if you need to register as an MCP tool provider, export the tool list and call routing here according to platform requirements.
"""

from typing import Dict, Any
from ..tool import TOOL_REGISTRY, invoke_tool, get_tool_specs

def list_tools() -> Dict[str, Any]:
    """MCP: Return tool list and parameter JSON Schema."""
    return get_tool_specs()

def call_tool(tool_name: str, args: Dict[str, Any]):
    """MCP: Call entry point (internally still uses local invoke_tool)."""
    return invoke_tool(tool_name, args)