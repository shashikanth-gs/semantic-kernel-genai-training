"""
MCP Notes Server - A simple MCP-compliant tool server

This server provides a tool to summarize notes from text files.
It demonstrates the Model Context Protocol (MCP) standard for tool communication.

Run this server first before running stage5_mcp_tool.py
"""

from flask import Flask, request, jsonify
import os

app = Flask(__name__)


def summarize_notes(path: str) -> str:
    """
    Read and summarize a text file.
    
    Args:
        path: Path to the text file
        
    Returns:
        Summary of the file content
    """
    try:
        if not os.path.exists(path):
            return f"Error: File not found at {path}"
        
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Simple summarization: first 200 chars + word count
        word_count = len(text.split())
        char_count = len(text)
        line_count = len(text.split('\n'))
        
        preview = text[:200]
        if len(text) > 200:
            preview += "..."
        
        summary = f"""
File Summary for: {path}
-----------------------------------------
Lines: {line_count}
Words: {word_count}
Characters: {char_count}

Preview:
{preview}
-----------------------------------------
"""
        return summary.strip()
    
    except Exception as e:
        return f"Error reading file: {str(e)}"


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "notes_tool"})


@app.route('/mcp/tools', methods=['GET'])
def get_tools():
    """
    MCP endpoint to list available tools.
    Returns tool metadata in MCP format.
    """
    tools = [
        {
            "name": "summarize_notes",
            "description": "Summarize the text from a file. Provides word count, line count, and preview.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Absolute path to the text file to summarize"
                    }
                },
                "required": ["path"]
            }
        }
    ]
    
    return jsonify({"tools": tools})


@app.route('/mcp/execute', methods=['POST'])
def execute_tool():
    """
    MCP endpoint to execute a tool.
    Expects JSON with 'tool_name' and 'parameters'.
    """
    try:
        data = request.json
        tool_name = data.get('tool_name')
        parameters = data.get('parameters', {})
        
        if tool_name == 'summarize_notes':
            path = parameters.get('path')
            if not path:
                return jsonify({
                    "error": "Missing required parameter: path"
                }), 400
            
            result = summarize_notes(path)
            return jsonify({
                "tool_name": tool_name,
                "result": result,
                "status": "success"
            })
        else:
            return jsonify({
                "error": f"Unknown tool: {tool_name}"
            }), 404
    
    except Exception as e:
        return jsonify({
            "error": str(e),
            "status": "error"
        }), 500


@app.route('/mcp', methods=['GET'])
def mcp_info():
    """MCP server information endpoint."""
    return jsonify({
        "name": "notes_tool",
        "version": "1.0.0",
        "description": "MCP server for summarizing text files",
        "endpoints": {
            "tools": "/mcp/tools",
            "execute": "/mcp/execute",
            "health": "/health"
        }
    })


if __name__ == "__main__":
    print("=" * 60)
    print("MCP Notes Tool Server")
    print("=" * 60)
    print("\n✓ Starting MCP server on http://localhost:8000")
    print("\nAvailable endpoints:")
    print("  • GET  /mcp         - Server information")
    print("  • GET  /mcp/tools   - List available tools")
    print("  • POST /mcp/execute - Execute a tool")
    print("  • GET  /health      - Health check")
    print("\nServer is ready to accept requests...")
    print("Press Ctrl+C to stop the server\n")
    
    # Run the Flask server
    app.run(host='0.0.0.0', port=8000, debug=False)
