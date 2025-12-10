"""
Insurance Claims Agent Runtime - Bedrock AgentCore
"""
import os
import json
import logging
from dotenv import load_dotenv

from strands import Agent
from strands.models import BedrockModel
from strands.agent.conversation_manager import SlidingWindowConversationManager
from strands.agent.memory import InMemoryConversationMemory
from mcp.client.streamable_http import streamablehttp_client
from strands.tools.mcp import MCPClient
from bedrock_agentcore.runtime import BedrockAgentCoreApp

load_dotenv()

app = BedrockAgentCoreApp()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL")
BEARER_TOKEN = os.getenv("BEARER_TOKEN")

# Memory configuration
memory = InMemoryConversationMemory()
conversation_manager = SlidingWindowConversationManager(
    window_size=25,
    memory=memory
)

def initialize_agent():
    try:
        logger.info("Initializing Insurance Claims Agent...")
        
        headers = {"Authorization": f"Bearer {BEARER_TOKEN}"} if BEARER_TOKEN else {}
        
        mcp_client = MCPClient(lambda: streamablehttp_client(
            url=f"{MCP_SERVER_URL}/mcp",
            headers=headers
        ))
        
        mcp_client.__enter__()
        tools = mcp_client.list_tools_sync()
        logger.info(f"Loaded {len(tools)} tools from MCP server")
        
        model = BedrockModel(model_id="anthropic.claude-3-sonnet-20240229-v1:0")
        
        agent = Agent(
            model=model,
            tools=tools,
            conversation_manager=conversation_manager,
            memory=memory,
            system_prompt="""
            You are an AI assistant for Insurance Claims Processing. Help users with claim management.
            
            Available tools:
            - analyze_fraud_risk: Analyze claim for fraud indicators
            - validate_policy_coverage: Validate policy coverage
            - conduct_investigation: Conduct detailed investigation
            - get_claim_status: Get claim status
            - list_claims: List all claims
            
            Use these tools to help users manage insurance claims efficiently.
            """
        )
        
        logger.info("Agent initialized successfully")
        return agent, mcp_client
        
    except Exception as e:
        logger.error(f"Error initializing agent: {e}")
        return None, None

agent, mcp_client = initialize_agent()

@app.entrypoint
async def process_request(payload):
    """Process requests from AgentCore Runtime"""
    global agent, mcp_client
    
    try:
        user_message = payload.get("prompt", "No prompt provided")
        logger.info(f"Processing: {user_message}")
        
        if not agent:
            yield {"error": "Agent not initialized"}
            return
        
        stream = agent.stream_async(user_message)
        async for event in stream:
            if "data" in event:
                yield {"type": "chunk", "data": event["data"]}
            elif "current_tool_use" in event:
                tool_info = event["current_tool_use"]
                yield {
                    "type": "tool_use",
                    "tool_name": tool_info.get("name"),
                    "tool_input": tool_info.get("input")
                }
            elif "result" in event:
                result = event["result"]
                if hasattr(result, 'message') and hasattr(result.message, 'content'):
                    if isinstance(result.message.content, list):
                        final_response = result.message.content[0].get('text', '')
                    else:
                        final_response = str(result.message.content)
                else:
                    final_response = str(result)
                
                yield {"type": "complete", "final_response": final_response}
                
    except Exception as e:
        logger.error(f"Error processing request: {e}")
        yield {"error": str(e)}

if __name__ == "__main__":
    app.run()