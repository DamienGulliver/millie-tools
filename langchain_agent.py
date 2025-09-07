#!/usr/bin/env python3
"""
LangChain Agent that interfaces with BIM MCP Server
Translates natural language to MCP tool calls
"""

import asyncio
import json
import logging
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain.prompts import ChatPromptTemplate
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

# MCP imports
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MCPToolWrapper(BaseTool):
    """Wrapper to make MCP tools compatible with LangChain"""
    
    name: str = Field()
    description: str = Field()
    mcp_session: Any = Field()
    tool_name: str = Field()
    
    class Config:
        arbitrary_types_allowed = True
    
    def _run(self, **kwargs) -> str:
        """Synchronous wrapper for async MCP call"""
        return asyncio.run(self._arun(**kwargs))
    
    async def _arun(self, **kwargs) -> str:
        """Execute the MCP tool"""
        try:
            logger.info(f"Calling MCP tool: {self.tool_name} with args: {kwargs}")
            result = await self.mcp_session.call_tool(self.tool_name, kwargs)
            return json.dumps(result.content, indent=2)
        except Exception as e:
            logger.error(f"MCP tool call failed: {e}")
            return f"Error calling {self.tool_name}: {str(e)}"

class BIMAgent:
    """LangChain agent for BIM automation tasks"""
    
    def __init__(self, 
                 llm_provider: str = "openai",  # "openai" or "anthropic"
                 model_name: str = "gpt-4",
                 mcp_command: str = "millie-tools-launch-server"):
        
        self.mcp_command = mcp_command
        self.mcp_session = None
        self.tools = []
        self.agent = None
        self.agent_executor = None
        
        # Initialize LLM
        if llm_provider == "openai":
            self.llm = ChatOpenAI(model=model_name, temperature=0)
        elif llm_provider == "anthropic":
            self.llm = ChatAnthropic(model=model_name, temperature=0)
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}")
    
    async def initialize(self):
        """Initialize MCP connection and create agent"""
        try:
            # Connect to MCP server
            server_params = StdioServerParameters(
                command=self.mcp_command,
                args=[]
            )
            
            logger.info(f"Connecting to MCP server: {self.mcp_command}")
            self.mcp_client = stdio_client(server_params)
            self.read, self.write = await self.mcp_client.__aenter__()
            
            self.mcp_session = ClientSession(self.read, self.write)
            await self.mcp_session.__aenter__()
            await self.mcp_session.initialize()
            
            # Get available tools from MCP server
            mcp_tools = await self.mcp_session.list_tools()
            logger.info(f"Found {len(mcp_tools.tools)} MCP tools")
            
            # Wrap MCP tools for LangChain
            self.tools = []
            for tool in mcp_tools.tools:
                wrapped_tool = MCPToolWrapper(
                    name=tool.name,
                    description=tool.description or f"Execute {tool.name}",
                    mcp_session=self.mcp_session,
                    tool_name=tool.name
                )
                self.tools.append(wrapped_tool)
                logger.info(f"Wrapped tool: {tool.name}")
            
            # Create agent
            await self._create_agent()
            
        except Exception as e:
            logger.error(f"Failed to initialize BIM agent: {e}")
            raise
    
    async def _create_agent(self):
        """Create the LangChain agent with BIM-specific prompt"""
        
        system_prompt = """
You are a BIM (Building Information Modeling) automation assistant specialized in Revit tasks.
You help architects and engineers automate repetitive tasks using natural language commands.

Available BIM tools:
- get_revit_doors: Get information about doors in the model
- renumber_doors: Renumber doors using various patterns (sequential, by_level, clockwise)
- get_door_statistics: Get statistics about doors in the model
- reset_mock_data: Reset the mock data for testing

Key capabilities:
1. Door numbering: You can renumber doors sequentially, by level, or in other patterns
2. Door queries: You can find and list doors, filter by level
3. Door analysis: You can provide statistics and summaries

When users ask about door operations:
- Always confirm what you're about to do before making changes
- Provide clear feedback on what was accomplished
- Ask clarifying questions if the request is ambiguous

Examples of what you can do:
- "Renumber all doors starting from 101"
- "Show me doors on Level 2"
- "Renumber doors by level with prefix D-"
- "How many doors are in the model?"

Be conversational but precise. Always explain what you're doing.
"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        # Create agent
        self.agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Create executor
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=5
        )
        
        logger.info("BIM agent created successfully")
    
    async def chat(self, message: str) -> str:
        """Process a natural language message"""
        if not self.agent_executor:
            raise RuntimeError("Agent not initialized. Call initialize() first.")
        
        try:
            logger.info(f"Processing message: {message}")
            result = await self.agent_executor.ainvoke({"input": message})
            return result["output"]
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return f"I encountered an error: {str(e)}"
    
    async def cleanup(self):
        """Clean up MCP connection"""
        if self.mcp_session:
            await self.mcp_session.__aexit__(None, None, None)
        if hasattr(self, 'mcp_client'):
            await self.mcp_client.__aexit__(None, None, None)

class InteractiveBIMChat:
    """Interactive chat interface for BIM agent"""
    
    def __init__(self, llm_provider: str = "openai", model: str = "gpt-4"):
        self.agent = BIMAgent(llm_provider=llm_provider, model_name=model)
    
    async def start(self):
        """Start interactive chat session"""
        print("\n" + "="*60)
        print("🏗️  MILLIE TOOLS - BIM Automation Chat")
        print("="*60)
        print("Commands:")
        print("  - Type your BIM requests in natural language")
        print("  - 'help' - Show example commands")
        print("  - 'quit' - Exit the chat")
        print("="*60)
        
        try:
            # Initialize agent
            print("🔌 Connecting to MCP server...")
            await self.agent.initialize()
            print("✅ Connected! Ready for BIM automation.\n")
            
            # Chat loop
            while True:
                try:
                    user_input = input("🤖 You: ").strip()
                    
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        break
                    
                    elif user_input.lower() in ['help', 'h']:
                        self._show_help()
                        continue
                    
                    elif not user_input:
                        continue
                    
                    # Process with agent
                    print("🤔 Thinking...")
                    response = await self.agent.chat(user_input)
                    print(f"🏗️  Agent: {response}\n")
                    
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"❌ Error: {e}\n")
        
        finally:
            print("🔌 Disconnecting...")
            await self.agent.cleanup()
            print("👋 Goodbye!")
    
    def _show_help(self):
        """Show help message"""
        print("\n📖 Example Commands:")
        print("  • 'Show me all doors in the model'")
        print("  • 'Renumber doors starting from 101'")
        print("  • 'Renumber doors on Level 2 with prefix D-'")
        print("  • 'How many doors are on each level?'")
        print("  • 'Get door statistics'")
        print("  • 'Reset the mock data'")
        print("  • 'Renumber doors by level pattern'")
        print()

# CLI for testing
async def test_agent():
    """Test the BIM agent with sample commands"""
    print("🧪 Testing BIM Agent...")
    
    agent = BIMAgent(llm_provider="openai", model_name="gpt-4")
    
    try:
        await agent.initialize()
        
        test_commands = [
            "Show me all doors in the model",
            "Renumber all doors starting from 101",
            "Get door statistics",
            "Show me doors on Level 1 only"
        ]
        
        for cmd in test_commands:
            print(f"\n🤖 Testing: {cmd}")
            response = await agent.chat(cmd)
            print(f"📋 Response: {response}")
            print("-" * 50)
            
    finally:
        await agent.cleanup()

# Main execution
async def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        await test_agent()
    else:
        chat = InteractiveBIMChat()
        await chat.start()

if __name__ == "__main__":
    asyncio.run(main())