from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from db import (
    customer_info,
    get_recent_orders
)

from graph import graph


app = FastAPI()


# ===================================
# REQUEST MODELS
# ===================================

class CustomerRequest(BaseModel):
    customer_id: str


class ChatRequest(BaseModel):
    customer_id: str
    order_id: str
    query: str


# ===================================
# CUSTOMER LOGIN API
# ===================================

@app.post("/customer-login")
def customer_login(
    request: CustomerRequest
):

    customer = customer_info(
        request.customer_id
    )

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    orders = get_recent_orders(
        request.customer_id
    )

    return {

        "welcome_message":
        f"""
        Welcome {customer['full_name']}.

        You are a
        {customer['loyalty_tier']}
        loyalty member.

        Please select an order
        you would like help with.
        """,

        "customer_name":
            customer["full_name"],

        "loyalty_tier":
            customer["loyalty_tier"],

        "recent_orders":
            orders
    }


# ===================================
# CHAT API
# ===================================

@app.post("/chat")
def chat(
    request: ChatRequest
):

    result = graph.invoke(

        {

            "customer_id":
                request.customer_id,

            "order_id":
                request.order_id,

            "user_query":
                request.query,

            "logs": []
        }
    )

    return {

        "response":
            result.get("response"),

        "decision":
            result.get("decision"),

        "logs":
            result.get("logs")
    }