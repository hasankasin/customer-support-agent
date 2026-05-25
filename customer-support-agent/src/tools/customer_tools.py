"""Tools the agent can invoke. Each is a typed function with a clear docstring."""
import os
from typing import Optional

import psycopg2
from psycopg2.extras import RealDictCursor


def _conn():
    return psycopg2.connect(os.getenv("DB_URL"), cursor_factory=RealDictCursor)


def lookup_customer(email: str) -> dict:
    """Look up a customer by their email address.
    
    Returns customer profile including plan, signup date, and customer_id.
    Returns an error dict if customer not found.
    """
    with _conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE email = %s", (email,))
        row = cur.fetchone()
        if not row:
            return {"error": f"No customer found with email {email}"}
        return {
            "customer_id": row["customer_id"],
            "email": row["email"],
            "name": row["name"],
            "plan": row["plan"],
            "signup_date": str(row["signup_date"]),
        }


def get_order_status(order_id: str) -> dict:
    """Look up the current status of an order by order ID.
    
    Returns order details including status, amount, and shipping/delivery dates.
    """
    with _conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM orders WHERE order_id = %s", (order_id,))
        row = cur.fetchone()
        if not row:
            return {"error": f"No order found with ID {order_id}"}
        return {
            "order_id": row["order_id"],
            "product": row["product"],
            "amount": float(row["amount"]),
            "status": row["status"],
            "ordered_at": str(row["ordered_at"]),
            "shipped_at": str(row["shipped_at"]) if row["shipped_at"] else None,
            "delivered_at": str(row["delivered_at"]) if row["delivered_at"] else None,
        }


def process_refund(order_id: str, customer_confirmed: bool) -> dict:
    """Process a refund for an order. HIGH RISK — only call after explicit customer confirmation.
    
    Args:
        order_id: The order to refund
        customer_confirmed: True only if the customer has explicitly confirmed the amount.
    """
    if not customer_confirmed:
        return {"error": "Refund requires explicit customer confirmation. Confirm with customer first."}
    
    with _conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT amount, status FROM orders WHERE order_id = %s", (order_id,))
        order = cur.fetchone()
        if not order:
            return {"error": f"Order {order_id} not found"}
        if order["status"] == "cancelled":
            return {"error": "Order is already cancelled — no refund needed"}
        
        cur.execute("""
            INSERT INTO refunds (order_id, amount)
            VALUES (%s, %s)
            RETURNING refund_id
        """, (order_id, order["amount"]))
        refund_id = cur.fetchone()["refund_id"]
        
        cur.execute("UPDATE orders SET status = 'cancelled' WHERE order_id = %s", (order_id,))
        conn.commit()
        
        return {
            "refund_id": refund_id,
            "order_id": order_id,
            "amount": float(order["amount"]),
            "estimated_completion": "5-7 business days",
        }


def create_ticket(customer_email: str, subject: str, body: str) -> dict:
    """Create a support ticket for human follow-up.
    
    Use this when the customer's issue requires a human agent or specialized team.
    """
    with _conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT customer_id FROM customers WHERE email = %s", (customer_email,))
        customer = cur.fetchone()
        if not customer:
            return {"error": "Customer not found"}
        
        cur.execute("""
            INSERT INTO tickets (customer_id, subject, body)
            VALUES (%s, %s, %s)
            RETURNING ticket_id
        """, (customer["customer_id"], subject, body))
        ticket_id = cur.fetchone()["ticket_id"]
        conn.commit()
        
        return {
            "ticket_id": ticket_id,
            "subject": subject,
            "estimated_response": "24 hours",
        }


def escalate_to_human(reason: str) -> dict:
    """Transfer the conversation to a live human agent.
    
    Use when:
    - Customer explicitly asks for a human
    - Customer is angry/frustrated
    - Issue is outside support scope (legal, billing disputes)
    """
    return {
        "escalated": True,
        "reason": reason,
        "message": "Connecting you to a human agent now. Average wait time: 2 minutes.",
    }


# Tool registry — used by the agent
TOOL_FUNCTIONS = {
    "lookup_customer": lookup_customer,
    "get_order_status": get_order_status,
    "process_refund": process_refund,
    "create_ticket": create_ticket,
    "escalate_to_human": escalate_to_human,
}
