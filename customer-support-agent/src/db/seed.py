"""Seed support DB with sample customers and orders."""
import os
import random
from datetime import datetime, timedelta

import psycopg2

random.seed(42)


def main():
    conn = psycopg2.connect(os.getenv("DB_URL"))
    cur = conn.cursor()
    
    cur.execute("""
        DROP TABLE IF EXISTS conversations, messages, refunds, tickets, orders, customers CASCADE;
        
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            email TEXT UNIQUE,
            name TEXT,
            plan TEXT,
            signup_date DATE
        );
        
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT REFERENCES customers(customer_id),
            product TEXT,
            amount NUMERIC,
            status TEXT,
            ordered_at TIMESTAMP,
            shipped_at TIMESTAMP,
            delivered_at TIMESTAMP
        );
        
        CREATE TABLE refunds (
            refund_id SERIAL PRIMARY KEY,
            order_id TEXT REFERENCES orders(order_id),
            amount NUMERIC,
            requested_at TIMESTAMP DEFAULT NOW(),
            status TEXT DEFAULT 'processing'
        );
        
        CREATE TABLE tickets (
            ticket_id SERIAL PRIMARY KEY,
            customer_id TEXT REFERENCES customers(customer_id),
            subject TEXT,
            body TEXT,
            created_at TIMESTAMP DEFAULT NOW(),
            status TEXT DEFAULT 'open'
        );
        
        CREATE TABLE conversations (
            conversation_id TEXT PRIMARY KEY,
            customer_email TEXT,
            started_at TIMESTAMP DEFAULT NOW()
        );
        
        CREATE TABLE messages (
            message_id SERIAL PRIMARY KEY,
            conversation_id TEXT REFERENCES conversations(conversation_id),
            role TEXT,
            content TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)
    
    plans = ["basic", "pro", "enterprise"]
    for i in range(1, 51):
        cur.execute("""
            INSERT INTO customers (customer_id, email, name, plan, signup_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            f"C{i:05d}",
            f"customer{i}@example.com",
            f"Customer {i}",
            random.choice(plans),
            datetime(2024, 1, 1) + timedelta(days=random.randint(0, 700)),
        ))
    
    products = ["Wireless Headphones", "Smart Watch", "Bluetooth Speaker", "USB-C Cable", "Phone Stand"]
    statuses = ["delivered", "shipped", "pending", "cancelled"]
    weights = [0.7, 0.15, 0.1, 0.05]
    
    for i in range(1, 201):
        ordered_at = datetime(2026, 1, 1) + timedelta(days=random.randint(0, 140))
        status = random.choices(statuses, weights=weights)[0]
        shipped_at = ordered_at + timedelta(days=1) if status != "pending" else None
        delivered_at = ordered_at + timedelta(days=random.randint(3, 7)) if status == "delivered" else None
        
        cur.execute("""
            INSERT INTO orders (order_id, customer_id, product, amount, status, ordered_at, shipped_at, delivered_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            f"ORD-{i:06d}",
            f"C{random.randint(1, 50):05d}",
            random.choice(products),
            round(random.uniform(20, 500), 2),
            status,
            ordered_at, shipped_at, delivered_at,
        ))
    
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM customers")
    print(f"Customers: {cur.fetchone()[0]}")
    cur.execute("SELECT COUNT(*) FROM orders")
    print(f"Orders: {cur.fetchone()[0]}")
    print("\nSample emails for testing:")
    cur.execute("SELECT email FROM customers LIMIT 3")
    for row in cur.fetchall():
        print(f"  {row[0]}")
    print("\nSample order IDs for testing:")
    cur.execute("SELECT order_id FROM orders LIMIT 5")
    for row in cur.fetchall():
        print(f"  {row[0]}")


if __name__ == "__main__":
    main()
