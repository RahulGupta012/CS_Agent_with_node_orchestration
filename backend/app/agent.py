from typing import TypedDict

from langgraph.graph import StateGraph, END

from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.prompts import ChatPromptTemplate

from pydantic import BaseModel, Field

from dotenv import load_dotenv


# =========================================
# LOAD ENV
# =========================================

load_dotenv()

# load_dotenv("../.env")


# =========================================
# GEMINI LLM
# =========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0
)


# =========================================
# STRUCTURED OUTPUT
# =========================================

class IntentOutput(BaseModel):

    intent: str = Field(
        description="Intent of the user"
    )



structured_llm = llm.with_structured_output(
    IntentOutput
)


# =========================================
# LANGGRAPH STATE
# =========================================

class AgentState(TypedDict):

    user_query: str

    intent: dict


# =========================================
# PROMPT
# =========================================

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
            You are an AI e-commerce customer support assistant.

            Your job is to extract structured intent from user queries.

            Extract:
            - intent
            

            Possible intents:
            - refund_request
            - exchange_request
            - order_status
            - complaint
            - unknown

            Return clean structured data only.
            """
        ),

        (
            "human",
            "{query}"
        )
    ]
)


# =========================================
# NODE
# =========================================

def extract_intent_node(state: AgentState):

    chain = prompt | structured_llm

    result = chain.invoke({
        "query": state["user_query"]
    })

    return {
        "intent": result.model_dump()
    }


# =========================================
# BUILD GRAPH
# =========================================

graph_builder = StateGraph(AgentState)

graph_builder.add_node(
    "extract_intent",
    extract_intent_node
)

graph_builder.set_entry_point(
    "extract_intent"
)

graph_builder.add_edge(
    "extract_intent",
    END
)

graph = graph_builder.compile()


# =========================================
# TEST
# =========================================

# if __name__ == "__main__":

#     user_query = """
#     I received damaged headphones and want refund.
#     """

#     result = graph.invoke({
#         "user_query": user_query
#     })

#     print(result)