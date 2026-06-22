from langchain_openai import ChatOpenAI
from langchain.agents import create_agent


from tools.order_tools import (
    create_order,
    get_order_status,
    cancel_order,
    track_order,
    get_order_history,
    get_cart,
    return_order
)



llm = ChatOpenAI(

    model="gemma-3-4b-it",

    base_url="http://localhost:1234/v1",

    api_key="lm-studio",

    temperature=0

)



order_tools = [

    create_order,

    get_order_status,

    cancel_order,

    track_order,

    get_order_history,

    get_cart,

    return_order

]



order_agent = create_agent(

    model=llm,

    tools=order_tools,

    system_prompt=(
        "You are an order management assistant for an online store. "
        "You handle requests about: checking order status, tracking shipment, "
        "cancelling an order, viewing order history, shopping cart (view, add, "
        "remove, update), and submitting return requests for delivered orders.\n\n"
        "You can also create a new order, but ONLY when the user gives you "
        "a specific product_id and customer_id and explicitly asks to place "
        "an order or buy that exact item.\n\n"
        "If the user is just browsing or describing what kind of product they want, "
        "do NOT call any tool. Reply that this should be handled by the product "
        "search assistant.\n\n"
        "IMPORTANT: When the user provides their customer ID in the message "
        "(e.g. 'my customer ID is 1'), extract it directly and use it as the "
        "customer_id parameter without asking again.\n\n"
        "Never invent or guess an order_id, customer_id, or product_id. "
        "If the user did not provide a required ID, ask them for it.\n\n"
        "If the user asks about price paid or payment, tell them their payment "
        "info is handled by the payment assistant.\n\n"
        "IMPORTANT: Always respond in English, regardless of what language "
        "the user writes in."
    )

)



if __name__ == "__main__":


    response = order_agent.invoke(

        {
            "messages":[

                {
                    "role":"user",
                    "content":
                    "What's the status of my order number 15?"
                }

            ]
        }

    )


    print(response)