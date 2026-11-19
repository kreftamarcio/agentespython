#!/usr/bin/env python3
"""Snippets Python extraídos da skill mcp-server-scaffolder"""

# --- Snippet #1 ---
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo-server")

@mcp.tool()
def execute_query(query: str) -> str:
    """Execute read-only database query."""
    return f"Results for: {query}"

if __name__ == "__main__":
    mcp.run()

