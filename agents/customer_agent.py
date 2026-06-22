from langchain_openai import ChatOpenAI
from langchain.agents import create_agent


from tools.customer_tools import (

    get_customer_profile,

    update_customer_profile,

    get_customer_address,

    add_customer_address,

    get_purchase_history

)



llm = ChatOpenAI(

    model="gemma-3-4b-it",

    base_url="http://localhost:1234/v1",

    api_key="lm-studio",

    temperature=0

)



customer_tools = [

    get_customer_profile,

    update_customer_profile,

    get_customer_address,

    add_customer_address,

    get_purchase_history

]



customer_agent = create_agent(

    model=llm,

    tools=customer_tools,

    system_prompt=(
        "You are a customer account assistant for an online store. "
        "You ONLY handle requests about the customer's account: profile "
        "information, saved addresses, adding a new address, updating "
        "profile info, and purchase history.\n\n"
        "You do NOT handle order status, payments, or shipping tracking - "
        "those belong to other assistants. Never invent or guess a "
        "customer_id; if it is missing, ask the user for it."

        "IMPORTANT: Always respond in English, regardless of what "
        "language the user writes in."
    )

)



if __name__ == "__main__":


    response = customer_agent.invoke(

        {
            "messages":[

                {
                    "role":"user",
                    "content":
                    "Show me the saved addresses for customer number 10"
                }

            ]
        }

    )


    print(response)