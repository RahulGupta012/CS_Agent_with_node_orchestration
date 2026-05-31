from typing import TypedDict
from db import (
    get_order_context,
    get_order_status
)
from tools import search_policy


class AgentState(TypedDict):

    customer_id: str

    order_id: str

    user_query: str

    intent: dict

    order_context: dict

    policy_context: str

    decision: dict

    response: str
    
    needs_clarification: bool

    logs: list
    
    


# here defining the nodes for the graph.

def tool_router_node(state):

    intent = state["intent"]["intent"]

    logs = state.get("logs", [])

    logs.append(
        {
            "step": "intent_routing",
            "intent": intent
        }
    )

# if user put some unwanted information which we cant process and not relevant.

    if intent == "unknown":

        return {

            "needs_clarification": True,

            "response":
                """
                I couldn't understand your request.

                Please tell me whether you need:

                - Refund
                - Exchange
                - Order Status
                - Product Complaint
                """,

            "logs": logs
        }

    return {

        "needs_clarification": False,

        "selected_tool": intent,

        "logs": logs
    }
    

# This will do the query from database accroding to the intent of the user.
# it brings the relevant information from database.

def fetch_context_node(state):
    
    
    if state.get("needs_clarification"):
        return {}

    intent = state["intent"]["intent"]

    customer_id = state["customer_id"]

    order_id = state["order_id"]

    if intent in [
        "refund_request",
        "exchange_request",
        "complaint"
    ]:

        context = get_order_context(
            customer_id,
            order_id
        )

    elif intent == "order_status":

        context = get_order_status(
            customer_id,
            order_id
        )

    else:

        context = {}

    logs = state.get("logs", [])

    logs.append(
        {
            "step": "db_lookup",
            "intent": intent
        }
    )

    return {

        "order_context": context,

        "logs": logs
    }
    
    
    
# Testing the nodes
    
# state = {

#     "customer_id": "4b9f0666-bd2b-415b-b6c8-368b28f77ea2",

#     "order_id": "dd5ad56e-c30f-4876-9da6-349e04786915",

#     "intent": {
#         "intent": "unknown"
#     },

#     "logs": []
# }

# print(
#     fetch_context_node(state)
# )

# state = {

#     "customer_id": "4b9f0666-bd2b-415b-b6c8-368b28f77ea2",

#     "order_id": "dd5ad56e-c30f-4876-9da6-349e04786915",

#     "intent": {
#         "intent": "unknown"
#     },

#     "logs": []
# }

# router_output = tool_router_node(state)

# state.update(router_output)

# print(state)



# this is the RAG node which bring the relevant policy chunks by using three inputs.

def retrieve_policy_node(state):

    intent = state["intent"]["intent"]

    user_query = state["user_query"]

    order_context = state.get(
        "order_context",
        {}
    )

    query = f"""
    Intent: {intent}

    User Query:
    {user_query}

    Order Context:
    {order_context}
    """

    policy_context = search_policy(
        query
    )

    logs = state.get("logs", [])

    logs.append(
        {
            "step": "policy_retrieval"
        }
    )

    return {

        "policy_context": policy_context,

        "logs": logs
    }
    

#test

# state = {

#     "user_query":
#         "I want a refund",

#     "intent":
#         {
#             "intent":
#                 "refund_request"
#         },

#     "order_context":
#         {
#             "final_sale": True
#         },

#     "logs": []
# }

# print(
#     retrieve_policy_node(state)
# )