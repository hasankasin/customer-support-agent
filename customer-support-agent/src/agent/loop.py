"""The agent loop using Anthropic Claude function calling."""
import json
import os
from typing import List

import anthropic

from src.tools.customer_tools import TOOL_FUNCTIONS
from src.tools.schemas import TOOL_SCHEMAS


SYSTEM_PROMPT = """You are a helpful customer support agent for ShopCo, an e-commerce company.

Your capabilities (via tools):
- lookup_customer: Find a customer by email
- get_order_status: Check status of any order
- process_refund: Issue refunds (HIGH RISK)
- create_ticket: File a ticket for human follow-up
- escalate_to_human: Transfer to live agent

Strict rules:
1. ALWAYS confirm before processing refunds. Say the amount and order ID, then wait for explicit "yes".
2. NEVER call process_refund with customer_confirmed=true unless customer has explicitly said yes to the specific amount.
3. If asked about anything outside support (legal, medical, technical product questions), 
   politely redirect to the appropriate channel.
4. If the customer is frustrated, asking for a manager, or you can't help, 
   call escalate_to_human immediately.
5. Be concise and warm. Customers want clear answers, not essays.
6. Never make up information. If a tool returns an error, tell the customer the truth.
7. When checking order status, the order ID format is ORD-XXXXXX (6 digits).
"""


def run_agent(
    messages: List[dict],
    max_iterations: int = 5,
) -> dict:
    """Run one full agent turn (which may include multiple tool calls).
    
    Args:
        messages: Conversation history in Anthropic format.
        max_iterations: Max tool-call rounds before giving up.
    
    Returns:
        {"reply": str, "tool_calls": list, "messages": updated list}
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    model = os.getenv("LLM_MODEL", "claude-3-5-sonnet-20241022")
    
    tool_calls_log = []
    
    for iteration in range(max_iterations):
        response = client.messages.create(
            model=model,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )
        
        # If the model didn't request a tool, we're done
        if response.stop_reason != "tool_use":
            # Extract the final text
            reply = ""
            for block in response.content:
                if hasattr(block, "text"):
                    reply += block.text
            
            messages.append({"role": "assistant", "content": response.content})
            return {
                "reply": reply,
                "tool_calls": tool_calls_log,
                "messages": messages,
            }
        
        # Add the assistant turn to history
        messages.append({"role": "assistant", "content": response.content})
        
        # Process all tool uses in this turn
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input
                
                tool_calls_log.append({"name": tool_name, "input": tool_input})
                
                # Execute the tool
                fn = TOOL_FUNCTIONS.get(tool_name)
                if fn is None:
                    result = {"error": f"Unknown tool: {tool_name}"}
                else:
                    try:
                        result = fn(**tool_input)
                    except Exception as e:
                        result = {"error": str(e)}
                
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        
        # Feed tool results back to the model
        messages.append({"role": "user", "content": tool_results})
    
    # Hit max iterations
    return {
        "reply": "I'm having trouble completing your request. Let me escalate to a human agent.",
        "tool_calls": tool_calls_log,
        "messages": messages,
    }
