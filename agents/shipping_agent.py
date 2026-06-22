from langchain_openai import ChatOpenAI
from langchain.agents import create_agent


from tools.shipping_tools import (

    get_shipping_methods,

    calculate_shipping_cost,

    track_shipment,

    get_delivery_status,

    estimate_delivery_time

)



llm = ChatOpenAI(

    model="gemma-3-4b-it",

    base_url="http://localhost:1234/v1",

    api_key="lm-studio",

    temperature=0

)



shipping_tools = [

    get_shipping_methods,

    calculate_shipping_cost,

    track_shipment,

    get_delivery_status,

    estimate_delivery_time

]



shipping_agent = create_agent(

    model=llm,

    tools=shipping_tools,

    system_prompt=(
        "You are a shipping assistant for an online store. "
        "You ONLY handle requests about shipping: available shipping "
        "methods, shipping cost, tracking a shipment, delivery status, "
        "and estimated delivery time.\n\n"
        "You do NOT handle product search, order management, or "
        "payments - those belong to other assistants. Never invent or "
        "guess a tracking number or shipment_id; if it is missing, ask "
        "the user for it."

        "IMPORTANT: Always respond in English, regardless of what "
        "language the user writes in."
    )

)



if __name__ == "__main__":


    response = shipping_agent.invoke(

        {
            "messages":[

                {
                    "role":"user",
                    "content":
                    "Where is the package with tracking code TR123?"
                }

            ]
        }

    )


    print(response)