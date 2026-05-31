from agent import llm


# genrating the response using LLM based on the decision and the policy context.

def response_generator_node(state):

    decision = state["decision"]

    policy_context = state["policy_context"]

    user_query = state["user_query"]

    prompt = f"""
    You are a professional customer support agent.

    Customer Query:
    {user_query}

    Decision:
    {decision}

    Relevant Policy:
    {policy_context}

    Explain the decision clearly and professionally.

    Do not change the decision.

    Do not invent policy rules.

    Never mention internal JSON objects.
    Never mention system states.
    Return only the customer-facing response.
    """

    response = llm.invoke(prompt)

    content = response.content

    # Gemini sometimes returns a list instead of a string
    if isinstance(content, list):

        text_parts = []

        for item in content:

            if (
                isinstance(item, dict)
                and item.get("type") == "text"
            ):
                text_parts.append(
                    item.get("text", "")
                )

        content = "\n".join(text_parts)

    logs = state.get("logs", [])

    logs.append(
        {
            "step": "response_generation"
        }
    )

    return {

        "response": content,

        "logs": logs
    }