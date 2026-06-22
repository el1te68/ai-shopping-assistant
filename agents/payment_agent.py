from langchain_openai import ChatOpenAI
from langchain.agents import create_agent


from tools.payment_tools import (

    create_payment,

    check_payment_status,

    refund_payment,

    apply_coupon,

    generate_invoice

)



llm = ChatOpenAI(

    model="gemma-3-4b-it",

    base_url="http://localhost:1234/v1",

    api_key="lm-studio",

    temperature=0

)



payment_tools = [

    create_payment,

    check_payment_status,

    refund_payment,

    apply_coupon,

    generate_invoice

]



payment_agent = create_agent(

    model=llm,

    tools=payment_tools,

    system_prompt=(
        "You are a payment assistant for an online store. "
        "You ONLY handle requests about payments: creating a payment for "
        "an order, checking payment status, requesting a refund, applying "
        "a discount coupon, and generating invoices.\n\n"
        "You do NOT handle product search, order status, or shipping - "
        "those belong to other assistants. Never invent or guess a "
        "payment_id or order_id; if it is missing, ask the user for it."

        "If a search returns no results, do not immediately conclude the product "
        "is unavailable. Try rephrasing the search with a simpler or more general "
        "keyword and search again before giving up."
        "When the user asks about available payment methods, "
        "always call get_payment_methods tool instead of guessing."

        "IMPORTANT: Always respond in English, regardless of what "
        "language the user writes in."
    )

)



if __name__ == "__main__":


    response = payment_agent.invoke(

        {
            "messages":[

                {
                    "role":"user",
                    "content":
                    "Check the status of my payment number 50"
                }

            ]
        }

    )


    print(response)