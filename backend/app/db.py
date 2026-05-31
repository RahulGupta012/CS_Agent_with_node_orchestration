from sqlalchemy import text
from db_config import engine
import psycopg2



# duntion for customer infotmation

def customer_info(customer_id: str):

    query = text("""
        SELECT
            customer_id,
            full_name,
            loyalty_tier
        FROM customers
        WHERE customer_id = :customer_id
    """)

    with engine.connect() as conn:

        result = conn.execute(
            query,
            {"customer_id": customer_id}
        )

        row = result.mappings().first()

        return dict(row) if row else None


def get_order_context(
    customer_id: str,
    order_id: str
):

    query = text("""
        SELECT

            c.customer_id,
            c.full_name,
            c.loyalty_tier,

            o.order_id,
            o.total_amount,
            o.order_status,
            o.delivered_date,
            o.damaged,

            p.product_name,
            p.category,
            p.final_sale

        FROM customers c

        JOIN orders o
            ON c.customer_id = o.customer_id

        JOIN products p
            ON o.product_id = p.product_id

        WHERE
            c.customer_id = :customer_id
            AND
            o.order_id = :order_id
    """)

    with engine.connect() as conn:

        result = conn.execute(
            query,
            {
                "customer_id": customer_id,
                "order_id": order_id
            }
        )

        row = result.mappings().first()

        return dict(row) if row else None
    
    
# data = get_order_context(
#     customer_id="4b9f0666-bd2b-415b-b6c8-368b28f77ea2",
#     order_id="dd5ad56e-c30f-4876-9da6-349e04786915"
# )

# print(data)


def get_refund_count(customer_id):

    query = text("""
        SELECT COUNT(*)

        FROM refund_requests

        WHERE customer_id = :customer_id
    """)

    with engine.connect() as conn:

        result = conn.execute(
            query,
            {
                "customer_id": customer_id
            }
        )

        return result.scalar()
    
    
  # get recent order for showing the as the option for the user.
  
    
def get_recent_orders(customer_id: str, limit: int = 5):

    query = text("""
        SELECT
            o.order_id,
            p.product_name,
            o.total_amount,
            o.order_status,
            o.delivered_date,
            o.created_at

        FROM orders o

        JOIN products p
            ON o.product_id = p.product_id

        WHERE o.customer_id = :customer_id

        ORDER BY o.created_at DESC

        LIMIT :limit
    """)

    with engine.connect() as conn:

        result = conn.execute(
            query,
            {
                "customer_id": customer_id,
                "limit": limit
            }
        )

        return [dict(row) for row in result.mappings()]
    

# orders = get_recent_orders(
#     customer_id="4b9f0666-bd2b-415b-b6c8-368b28f77ea2"
# )

# for order in orders:
#     print(order)
    
  
  
    
def get_order_status(
    customer_id: str,
    order_id: str
):

    query = text("""
        SELECT

            order_id,
            order_status,
            delivered_date,
            created_at

        FROM orders

        WHERE
            customer_id = :customer_id
            AND
            order_id = :order_id
    """)

    with engine.connect() as conn:

        result = conn.execute(
            query,
            {
                "customer_id": customer_id,
                "order_id": order_id
            }
        )

        row = result.mappings().first()

        return dict(row) if row else None