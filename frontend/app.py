import streamlit as st
import requests

# API_BASE_URL = "http://127.0.0.1:8000"
API_BASE_URL = "http://backend:8000"

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI Customer Support Agent",
    page_icon="🤖",
    layout="wide"
)

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "logged_in": False,
    "customer_id": None,
    "customer_name": None,
    "loyalty_tier": None,
    "recent_orders": [],
    "selected_order": None,
    "selected_order_label": None,
    "messages": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🛒 Customer Support")

    # -----------------------
    # LOGIN
    # -----------------------

    if not st.session_state.logged_in:

        customer_id = st.text_input(
            "Customer ID"
        )

        if st.button("Login"):

            try:

                response = requests.post(
                    f"{API_BASE_URL}/customer-login",
                    json={
                        "customer_id": customer_id
                    },
                    timeout=30
                )

                if response.status_code == 200:

                    data = response.json()

                    st.session_state.logged_in = True

                    st.session_state.customer_id = (
                        customer_id
                    )

                    st.session_state.customer_name = (
                        data["customer_name"]
                    )

                    st.session_state.loyalty_tier = (
                        data["loyalty_tier"]
                    )

                    st.session_state.recent_orders = (
                        data["recent_orders"]
                    )

                    # Default select first order
                    if len(data["recent_orders"]) > 0:

                        first_order = (
                            data["recent_orders"][0]
                        )

                        st.session_state.selected_order = (
                            first_order["order_id"]
                        )

                        st.session_state.selected_order_label = (
                            f"{first_order['product_name']} | "
                            f"₹{first_order['total_amount']} | "
                            f"{first_order['order_status']}"
                        )

                    st.rerun()

                else:

                    st.error(
                        "Customer not found"
                    )

            except Exception as e:

                st.error(
                    f"API Error: {str(e)}"
                )

    # -----------------------
    # CUSTOMER PANEL
    # -----------------------

    else:

        st.success(
            st.session_state.customer_name
        )

        st.write(
            f"⭐ Loyalty Tier: "
            f"{st.session_state.loyalty_tier}"
        )

        st.divider()

        st.subheader(
            "Recent Orders"
        )

        orders = (
            st.session_state.recent_orders
        )

        if len(orders) > 0:

            order_options = {}

            for order in orders:

                label = (
                    f"{order['product_name']} | "
                    f"₹{order['total_amount']} | "
                    f"{order['order_status']}"
                )

                order_options[label] = (
                    order["order_id"]
                )

            labels = list(
                order_options.keys()
            )

            current_index = 0

            if (
                st.session_state.selected_order_label
                in labels
            ):
                current_index = labels.index(
                    st.session_state.selected_order_label
                )

            selected_label = st.selectbox(
                "Select Order",
                labels,
                index=current_index,
                key="order_selector"
            )

            st.session_state.selected_order_label = (
                selected_label
            )

            st.session_state.selected_order = (
                order_options[selected_label]
            )

        else:

            st.warning(
                "No recent orders found."
            )

        st.divider()

        if st.button("Logout"):

            st.session_state.clear()

            st.rerun()

# ==========================================
# MAIN PAGE
# ==========================================

st.title(
    "🤖 AI Customer Support Agent"
)

st.caption(
    "Refunds • Exchanges • Order Status • Complaints"
)

# ==========================================
# LOGIN CHECK
# ==========================================

if not st.session_state.logged_in:

    st.info(
        "Enter Customer ID to continue."
    )

    st.stop()

# ==========================================
# ORDER CHECK
# ==========================================

if st.session_state.selected_order is None:

    st.warning(
        "Please select an order."
    )

    st.stop()

# ==========================================
# CUSTOMER INFO
# ==========================================

st.markdown(
    f"""
### Welcome {st.session_state.customer_name}

**Loyalty Tier:** {st.session_state.loyalty_tier}

**Selected Order:** {st.session_state.selected_order_label}
"""
)

st.divider()

# ==========================================
# CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )

# ==========================================
# CHAT INPUT
# ==========================================

user_query = st.chat_input(
    "How can I help you today?"
)

if user_query:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_query
        }
    )

    with st.chat_message("user"):

        st.markdown(
            user_query
        )

    payload = {

        "customer_id":
            st.session_state.customer_id,

        "order_id":
            st.session_state.selected_order,

        "query":
            user_query
    }

    try:

        response = requests.post(
            f"{API_BASE_URL}/chat",
            json=payload,
            timeout=60
        )

        data = response.json()

        assistant_response = data.get(
            "response",
            "No response received."
        )

    except Exception as e:

        assistant_response = (
            f"Error: {str(e)}"
        )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_response
        }
    )

    st.rerun()