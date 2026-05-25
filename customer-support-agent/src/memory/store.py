"""Persistent conversation memory."""
import os
import uuid
from typing import List

import psycopg2
from psycopg2.extras import RealDictCursor


def _conn():
    return psycopg2.connect(os.getenv("DB_URL"), cursor_factory=RealDictCursor)


def get_or_create_conversation(customer_email: str) -> str:
    """Get the most recent open conversation, or start a new one."""
    with _conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT conversation_id FROM conversations
            WHERE customer_email = %s
            ORDER BY started_at DESC LIMIT 1
        """, (customer_email,))
        row = cur.fetchone()
        if row:
            return row["conversation_id"]
        
        # Create new
        cid = str(uuid.uuid4())
        cur.execute("""
            INSERT INTO conversations (conversation_id, customer_email)
            VALUES (%s, %s)
        """, (cid, customer_email))
        conn.commit()
        return cid


def save_message(conversation_id: str, role: str, content: str) -> None:
    """Persist a single message."""
    with _conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO messages (conversation_id, role, content)
            VALUES (%s, %s, %s)
        """, (conversation_id, role, content))
        conn.commit()


def get_history(conversation_id: str, max_messages: int = 20) -> List[dict]:
    """Load the last N messages of a conversation."""
    with _conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT role, content FROM messages
            WHERE conversation_id = %s
            ORDER BY created_at ASC
            LIMIT %s
        """, (conversation_id, max_messages))
        return [{"role": r["role"], "content": r["content"]} for r in cur.fetchall()]
