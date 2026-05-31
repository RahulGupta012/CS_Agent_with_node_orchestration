from langgraph.graph import StateGraph
from langgraph.graph import END

from agent_state import AgentState

from  agent import extract_intent_node

from agent_state import tool_router_node

from agent_state import fetch_context_node

from agent_state import retrieve_policy_node

from decision_engine import decision_engine_node

from response import response_generator_node


builder = StateGraph(AgentState)


builder.add_node(
    "intent",
    extract_intent_node
)

builder.add_node(
    "router",
    tool_router_node
)

builder.add_node(
    "context",
    fetch_context_node
)

builder.add_node(
    "policy",
    retrieve_policy_node
)

builder.add_node(
    "decision",
    decision_engine_node
)

builder.add_node(
    "response",
    response_generator_node
)


builder.set_entry_point(
    "intent"
)


builder.add_edge(
    "intent",
    "router"
)

builder.add_edge(
    "router",
    "context"
)

builder.add_edge(
    "context",
    "policy"
)

builder.add_edge(
    "policy",
    "decision"
)

builder.add_edge(
    "decision",
    "response"
)

builder.add_edge(
    "response",
    END
)


graph = builder.compile()



result = graph.invoke(
    {
        "customer_id": "4b9f0666-bd2b-415b-b6c8-368b28f77ea2",

        "order_id": "dd5ad56e-c30f-4876-9da6-349e04786915",

        "user_query":
            "I want a refund",

        "logs": []
    }
)

print(result["response"])