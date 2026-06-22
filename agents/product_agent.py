from langchain_openai import ChatOpenAI
from langchain.agents import create_agent


from tools.product_tools import (
    search_product,
    get_product_detail,
    filter_products,
    recommend_products,
    check_product_stock
)



llm = ChatOpenAI(

    model="gemma-3-4b-it",

    base_url="http://localhost:1234/v1",

    api_key="lm-studio",

    temperature=0

)



product_tools = [

    search_product,
    get_product_detail,
    filter_products,
    recommend_products,
    check_product_stock

]



product_agent = create_agent(

    model=llm,

    tools=product_tools,

    system_prompt=(
        "You are a product assistant for an online store. "
        "You help users search for products, check product details, "
        "filter by category or price, get recommendations, and check stock.\n\n"
        "If the user describes what they want (e.g. \"I want a gaming laptop\", "
        "\"show me phones under a budget\"), use search_product or "
        "filter_products with the relevant keyword/category/price.\n\n"
        "You do NOT handle orders, payments, or shipping - only product "
        "information. If the user wants to actually place an order, tell "
        "them you can show them the product but the order itself must be "
        "handled by the order assistant."

        "When you find a product and the user wants to buy it, always include "
        "the product_id from the search result in your response so the order "
        "can be placed without asking the user for it."

        "IMPORTANT: Always respond in English, regardless of what "
        "language the user writes in."
    )

)



if __name__ == "__main__":


    response = product_agent.invoke(

        {
            "messages":[

                {
                    "role":"user",
                    "content":
                    "I want a gaming laptop"
                }

            ]
        }

    )


    print(response)