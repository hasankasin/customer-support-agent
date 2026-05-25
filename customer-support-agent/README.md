# Customer Support Agent

> A tool-using customer support agent with persistent memory. Looks up orders, processes refunds, creates tickets, and escalates to humans for complex cases. Built with Anthropic's function calling and Postgres-backed memory.

![Architecture](docs/images/architecture.png)

---

## What This Project Demonstrates

The most commercially valuable AI agent pattern in 2026. Demonstrates:

- **Function calling / tool use** — agent invokes typed Python functions
- **Multi-tool orchestration** — agent picks which tool to use based on context
- **Persistent memory** — conversations survive restarts, customer context loaded
- **Safety boundaries** — high-risk actions (refunds) require explicit confirmation
- **Human handoff** — agent knows when to escalate
- **Streaming responses** — character-by-character output

## The Business Problem

Customer support is expensive. A mid-sized SaaS company spends $500k-$5M per year on a support team handling 80% repetitive questions:

- "Where's my order?"
- "Can I get a refund?"
- "Reset my password"
- "What plan am I on?"

These have deterministic answers from your database. A well-designed support agent handles them automatically, freeing humans for the 20% that need judgment.

## Tool Selection

### Anthropic Claude

Best tool use stability in 2026. Claude rarely calls wrong tools, handles multi-step flows well, and gracefully refuses out-of-scope requests.

**Why not GPT-4?** GPT-4's function calling is also great. The project supports both via env var. Claude's slight edge: more conservative about destructive actions (refunds), better at structured outputs.

### Tools as Python Functions

Each tool is a typed Python function with a clear docstring. The framework converts these to JSON schemas the LLM understands:

```python
def get_order_status(order_id: str) -> dict:
    """Look up the current status of an order.
    
    Args:
        order_id: The customer's order ID, format ORD-XXXXXX
    
    Returns:
        Order details including status, total, shipped date
    """
    ...
```

### Postgres — Memory Store

Conversations are stored per-customer:
- `conversations` table: thread of messages
- `customers` table: stable profile data

On every turn, the agent loads the last N messages + customer profile as context.

### Streamlit — Chat UI

Simple chat interface for testing. In production, this would be a real chat widget on your website.

## The Tools

Five tools the agent can call:

| Tool | Risk | Description |
|------|------|-------------|
| `lookup_customer` | Low | Get customer profile by email |
| `get_order_status` | Low | Check status of an order |
| `process_refund` | High | Issue a refund. Requires confirmation. |
| `create_ticket` | Medium | File a support ticket for human follow-up |
| `escalate_to_human` | Low | Transfer the conversation to a live agent |

High-risk tools never execute immediately. The agent must:
1. Confirm with the customer ("To confirm, refund $X for order Y?")
2. Wait for explicit "yes"
3. Only then call the tool

## Architecture Walkthrough

![Architecture](docs/images/architecture.png)

Flow for a typical question:

1. Customer asks "Where's my order ORD-123456?"
2. Streamlit sends message to FastAPI
3. FastAPI loads customer's conversation history from Postgres
4. Agent (Claude) receives: system prompt + history + new message
5. Claude decides: "I need to call `get_order_status('ORD-123456')`"
6. The function executes against the order DB
7. Result returned to Claude
8. Claude formulates customer-facing response
9. Saved to Postgres, streamed back to UI

## The System Prompt

The agent's personality and rules:

```
You are a helpful customer support agent for ShopCo.

Capabilities:
- Look up customer information and orders
- Check order status
- Process refunds (with explicit customer confirmation)
- Create support tickets for complex issues
- Escalate to human agents

Rules:
1. ALWAYS confirm before processing refunds. Say the amount and order ID.
2. If asked about anything outside support (legal, medical, etc.), 
   politely redirect to the appropriate channel.
3. If the customer is frustrated or asking for a manager, 
   call escalate_to_human immediately.
4. Be concise. Customers want answers, not essays.
5. Never make up information. If you don't know, say so.
```

## How to Run It

```bash
git clone https://github.com/YOUR_USERNAME/customer-support-agent.git
cd customer-support-agent
cp .env.example .env  # set ANTHROPIC_API_KEY

docker compose up -d

# Seed sample data
docker compose exec api python -m src.db.seed

# Open the UI
open http://localhost:8501
```

Try these conversations:

> **You:** "Hi, what's the status of order ORD-000042?"
> **Agent:** *(calls get_order_status)* "Order ORD-000042 was delivered on May 18, 2026..."

> **You:** "I want a refund"
> **Agent:** "I can help with that. Which order would you like to refund?"
> **You:** "ORD-000042"
> **Agent:** "To confirm: refund $127.50 for order ORD-000042? (yes/no)"
> **You:** "yes"
> **Agent:** *(calls process_refund)* "Done. Refund will appear in 5-7 business days."

## What Would Be Different in Production

- **PII handling** — log redactions, GDPR data deletion flows
- **Rate limiting** — per-customer message limits
- **Tool-call audit** — every function call logged immutably
- **A/B testing** — compare agent versions on real conversations
- **Sentiment monitoring** — auto-escalate angry customers
- **Knowledge base RAG** — combine with Project 1 for FAQ answers
- **Multilingual** — detect language, respond in same
- **Voice** — Twilio integration for phone support

## License

MIT.

---

**Built by Hasan · Part of a 5-project AI Agent portfolio.**
