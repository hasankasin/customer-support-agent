"""Tool schemas in Anthropic's expected format."""

TOOL_SCHEMAS = [
    {
        "name": "lookup_customer",
        "description": "Look up a customer by email address. Returns profile data.",
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "description": "Customer email"}
            },
            "required": ["email"],
        },
    },
    {
        "name": "get_order_status",
        "description": "Get the status of an order by ID (format ORD-XXXXXX).",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID like ORD-000042"}
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "process_refund",
        "description": (
            "Process a refund. HIGH RISK. Only call after customer explicitly confirms "
            "the order_id AND amount. Otherwise pass customer_confirmed=false."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"},
                "customer_confirmed": {
                    "type": "boolean",
                    "description": "True only if customer has explicitly confirmed",
                },
            },
            "required": ["order_id", "customer_confirmed"],
        },
    },
    {
        "name": "create_ticket",
        "description": "Create a support ticket for follow-up by human team.",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_email": {"type": "string"},
                "subject": {"type": "string"},
                "body": {"type": "string"},
            },
            "required": ["customer_email", "subject", "body"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": "Transfer the conversation to a live human agent.",
        "input_schema": {
            "type": "object",
            "properties": {
                "reason": {"type": "string", "description": "Why escalation is needed"}
            },
            "required": ["reason"],
        },
    },
]
