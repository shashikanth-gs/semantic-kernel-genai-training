"""
Stage 5 - MCP Tool Integration

Objective: Show that agents can call external tools using the Model Context Protocol (MCP).

Concepts Covered:
- External tool integration via MCP
- Discovering tools from MCP servers
- Calling MCP tools through Semantic Kernel
- Standard protocol for tool communication

Prerequisites:
- Run mcp_notes_server.py first in a separate terminal
"""

import asyncio
import os
import requests
from dotenv import load_dotenv
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
from semantic_kernel.functions import kernel_function

# Load environment variables
load_dotenv()


class MCPToolWrapper:
    """
    Wrapper class to integrate MCP tools into Semantic Kernel.
    This class acts as a bridge between MCP protocol and SK plugins.
    """
    
    def __init__(self, mcp_server_url: str):
        self.mcp_server_url = mcp_server_url
        self.tools = {}
        self._discover_tools()
    
    def _discover_tools(self):
        """Discover available tools from the MCP server."""
        try:
            response = requests.get(f"{self.mcp_server_url}/tools")
            if response.status_code == 200:
                data = response.json()
                self.tools = {tool['name']: tool for tool in data.get('tools', [])}
                print(f"✓ Discovered {len(self.tools)} tools from MCP server")
                for tool_name in self.tools:
                    print(f"  - {tool_name}")
            else:
                print(f"⚠️  Failed to discover tools: {response.status_code}")
        except Exception as e:
            print(f"⚠️  Error connecting to MCP server: {e}")
    
    def _execute_mcp_tool(self, tool_name: str, parameters: dict) -> str:
        """Execute a tool on the MCP server."""
        try:
            response = requests.post(
                f"{self.mcp_server_url}/execute",
                json={
                    "tool_name": tool_name,
                    "parameters": parameters
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('result', 'No result returned')
            else:
                return f"Error executing tool: {response.status_code}"
        
        except Exception as e:
            return f"Error calling MCP server: {str(e)}"
    
    @kernel_function(
        name="summarize_notes",
        description="Summarize the text from a file using the MCP notes tool. Provides word count, line count, and content preview."
    )
    def summarize_notes(self, path: str) -> str:
        """
        Summarize a text file using the MCP tool.
        
        Args:
            path: Absolute path to the text file
            
        Returns:
            Summary of the file
        """
        print(f"  [MCP] Calling summarize_notes tool for: {path}")
        result = self._execute_mcp_tool("summarize_notes", {"path": path})
        return result


async def main():
    """Main function to demonstrate MCP tool integration."""
    print("=" * 60)
    print("Stage 5: MCP Tool Integration")
    print("=" * 60)
    
    # Check if MCP server is running
    mcp_server_url = "http://localhost:8000/mcp"
    
    print(f"\n🔍 Checking MCP server at {mcp_server_url}...")
    
    try:
        response = requests.get(f"{mcp_server_url}", timeout=2)
        if response.status_code == 200:
            server_info = response.json()
            print(f"✓ MCP Server connected: {server_info.get('name', 'Unknown')}")
        else:
            print("⚠️  MCP server not responding correctly")
    except Exception as e:
        print(f"\n❌ ERROR: Cannot connect to MCP server!")
        print(f"   {str(e)}")
        print("\n💡 Please start the MCP server first:")
        print("   python mcp_notes_server.py")
        return
    
    # Initialize the Kernel
    kernel = Kernel()
    
    # Get Azure OpenAI configuration
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    
    if not endpoint or not api_key:
        print("ERROR: Missing Azure OpenAI credentials!")
        return
    
    # Add Azure OpenAI service
    kernel.add_service(
        AzureChatCompletion(
            service_id="azure-gpt",
            deployment_name=deployment_name,
            endpoint=endpoint,
            api_key=api_key
        )
    )
    
    print("✓ Azure OpenAI connection established")
    
    # Create and register the MCP tool wrapper
    mcp_wrapper = MCPToolWrapper(mcp_server_url)
    kernel.add_plugin(mcp_wrapper, plugin_name="MCPTools")
    
    print("✓ MCP tools registered with kernel")
    
    # Create a sample notes file for testing
    sample_file_path = os.path.join(
        os.path.dirname(__file__),
        "sample_notes.txt"
    )
    
    if not os.path.exists(sample_file_path):
        sample_content = """Meeting Notes - Q4 Planning Session
Date: October 29, 2025

Attendees:
- Engineering Team
- Product Management
- Design Team

Key Discussion Points:
1. AI Agent Integration
   - Implement Semantic Kernel for orchestration
   - Add MCP tools for external integrations
   - Focus on weather and calendar skills

2. Timeline
   - Phase 1: Basic skills (2 weeks)
   - Phase 2: Multi-skill orchestration (3 weeks)
   - Phase 3: Planner implementation (2 weeks)
   - Phase 4: MCP tool integration (1 week)

3. Technical Decisions
   - Use Azure OpenAI for LLM capabilities
   - Python as primary development language
   - Flask for MCP server implementation

Action Items:
- [ ] Set up development environment
- [ ] Create sample skills (Weather, Calendar)
- [ ] Test MCP protocol integration
- [ ] Document best practices

Next Meeting: November 5, 2025
"""
        with open(sample_file_path, 'w', encoding='utf-8') as f:
            f.write(sample_content)
        print(f"✓ Created sample notes file: {sample_file_path}")
    
    # Set up for AI-driven function calling
    from semantic_kernel.connectors.ai.open_ai.prompt_execution_settings.azure_chat_prompt_execution_settings import (
        AzureChatPromptExecutionSettings,
    )
    from semantic_kernel.contents import ChatHistory
    
    execution_settings = AzureChatPromptExecutionSettings(
        service_id="azure-gpt",
        max_tokens=1000,
        temperature=0.7,
        function_call_behavior="auto"
    )
    
    chat_service = kernel.get_service(service_id="azure-gpt")
    
    # Example 1: Direct MCP tool invocation
    print("\n" + "=" * 60)
    print("Example 1: Direct MCP Tool Call")
    print("=" * 60)
    
    print(f"\n📄 Summarizing file: {sample_file_path}")
    
    result = mcp_wrapper.summarize_notes(path=sample_file_path)
    print(f"\n{result}")
    
    # Example 2: AI-driven MCP tool usage
    print("\n" + "=" * 60)
    print("Example 2: AI-Driven MCP Tool Usage")
    print("=" * 60)
    
    chat_history = ChatHistory()
    prompt = f"Please summarize the document at {sample_file_path} and tell me what the main topics are."
    
    print(f"\n💬 User request: '{prompt}'")
    print("\n🤖 AI is using MCP tool to read the file...\n")
    
    chat_history.add_user_message(prompt)
    
    response = await chat_service.get_chat_message_contents(
        chat_history=chat_history,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 AI Response:\n{response[0].content}")
    
    # Example 3: Extract specific information
    print("\n" + "=" * 60)
    print("Example 3: Extract Specific Information")
    print("=" * 60)
    
    chat_history2 = ChatHistory()
    prompt2 = f"Read the notes from {sample_file_path} and tell me what the action items are."
    
    print(f"\n💬 User request: '{prompt2}'")
    print("\n🤖 AI is processing with MCP tool...\n")
    
    chat_history2.add_user_message(prompt2)
    
    response2 = await chat_service.get_chat_message_contents(
        chat_history=chat_history2,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 AI Response:\n{response2[0].content}")
    
    # Example 4: Combine with other skills
    print("\n" + "=" * 60)
    print("Example 4: Multi-Tool Integration")
    print("=" * 60)
    
    # Add a simple weather skill
    class SimpleWeatherSkill:
        @kernel_function(
            name="get_weather",
            description="Get current weather for a location"
        )
        def get_weather(self, location: str) -> str:
            return f"The weather in {location} is sunny and 28°C."
    
    kernel.add_plugin(SimpleWeatherSkill(), plugin_name="WeatherSkill")
    
    chat_history3 = ChatHistory()
    prompt3 = (
        f"First, check the weather in Bengaluru. Then, read the meeting notes from "
        f"{sample_file_path} and suggest if we should have our next meeting outdoors."
    )
    
    print(f"\n💬 User request: '{prompt3}'")
    print("\n🤖 AI is orchestrating multiple tools (Weather + MCP)...\n")
    
    chat_history3.add_user_message(prompt3)
    
    response3 = await chat_service.get_chat_message_contents(
        chat_history=chat_history3,
        settings=execution_settings,
        kernel=kernel
    )
    
    print(f"\n📥 AI Response:\n{response3[0].content}")
    
    print("\n\n✅ Stage 5 Complete!")
    print("\nKey Takeaways:")
    print("  • MCP provides a standard protocol for tool communication")
    print("  • External tools can be discovered and called dynamically")
    print("  • MCP tools integrate seamlessly with Semantic Kernel")
    print("  • Agents can combine MCP tools with native skills")
    print("  • Standard interfaces enable interoperability")
    print("\n💡 MCP enables building extensible agent systems!")


if __name__ == "__main__":
    asyncio.run(main())
