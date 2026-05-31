from datetime import date

# condtional logic for the decision engine node
# according to the terms of the comapany.

def decision_engine_node(state):

    intent = state["intent"]["intent"]

    if intent != "refund_request":

        decision = {
            "status": "NOT_APPLICABLE"
        }

    else:

        order = state["order_context"]

        if not order:

            decision = {
                "status": "DENIED",
                "reason": "Order not found"
            }

        elif order["final_sale"]:

            decision = {
                "status": "DENIED",
                "reason": "Final sale items cannot be refunded"
            }

        elif order["total_amount"] > 500:

            decision = {
                "status": "ESCALATE",
                "reason": "Refund exceeds $500"
            }

        elif order["damaged"]:

            decision = {
                "status": "APPROVED",
                "reason": "Damaged product"
            }

        else:

            days_since_delivery = (
                date.today()
                - order["delivered_date"]
            ).days

            if days_since_delivery > 30:

                decision = {
                    "status": "DENIED",
                    "reason": "Outside refund window"
                }

            else:

                decision = {
                    "status": "APPROVED",
                    "reason": "Eligible refund"
                }

    logs = state.get("logs", [])

    logs.append(
        {
            "step": "decision_engine",
            "decision": decision
        }
    )

    return {

        "decision": decision,

        "logs": logs
    }
   
  
#Test 
   
# state = {

#     "intent": {
#         "intent": "refund_request"
#     },

#     "order_context": {

#         "final_sale": False,

#         "total_amount": 200,

#         "damaged": False,

#         "delivered_date": date(
#             2026,
#             5,
#             25
#         )
#     },

#     "logs": []
# } 
# result = decision_engine_node(state)

# print(result)