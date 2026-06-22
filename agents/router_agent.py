from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.errors import GraphRecursionError

from agents.product_agent import product_agent
from agents.order_agent import order_agent
from agents.customer_agent import customer_agent
from agents.payment_agent import payment_agent
from agents.shipping_agent import shipping_agent


llm = ChatOpenAI(
    model="gemma-3-4b-it",
    base_url="http://localhost:1234/v1",
    api_key="lm-studio",
    temperature=0
)


# Maximum number of steps (tool calls) each sub-agent is allowed to take
# before being forced to stop. Kept low so that if a sub-agent gets stuck
# in a loop (e.g. retrying random IDs), it fails fast instead of hanging
SUB_AGENT_RECURSION_LIMIT = 16


def _safe_invoke(agent, query: str, agent_name: str) -> str:
    """
    Safely invoke a sub-agent with a recursion_limit guard.
    If the agent gets stuck in a loop (e.g. due to a small local model
    behaving unpredictably), this returns a clean error message instead
    of hanging the server.
    """
    try:
        response = agent.invoke(
            {"messages": [{"role": "user", "content": query}]},
            config={"recursion_limit": SUB_AGENT_RECURSION_LIMIT}
        )
        return str(response["messages"][-1].content)

    except GraphRecursionError:
        return (
            f"Sorry, I couldn't process your request in the {agent_name} "
            "module (too many attempts). Please rephrase your request "
            "more clearly or with more specific details."
        )

    except Exception as e:
        return f"An error occurred in the {agent_name} module: {e}"


# ─────────────────────────────────────────────
# Sub-agent wrappers exposed as LangChain Tools
# ─────────────────────────────────────────────

@tool
def product_agent_tool(query: str) -> str:
    """
    Use this for anything related to products: searching for a product,
    checking price or details, getting recommendations, checking stock,
    comparing products, or filtering by price/category.

    Input:
    The user's request, in their own words.
    """
    return _safe_invoke(product_agent, query, "products")


@tool
def order_agent_tool(query: str) -> str:
    """
    Use this for anything related to existing orders: checking order
    status, cancelling an order, viewing order history, tracking an
    order, returning an order, or shopping cart operations.

    Input:
    The user's request, in their own words.
    """
    return _safe_invoke(order_agent, query, "orders")


@tool
def customer_agent_tool(query: str) -> str:
    """
    Use this for anything related to customer account information:
    profile details, saved addresses, adding a new address, purchase
    history, or filing a support ticket.

    Input:
    The user's request, in their own words.
    """
    return _safe_invoke(customer_agent, query, "customer info")


@tool
def payment_agent_tool(query: str) -> str:
    """
    Use this for anything related to payments: paying for an order,
    checking payment status, requesting a refund, applying a discount
    coupon, or getting an invoice.

    Input:
    The user's request, in their own words.
    """
    return _safe_invoke(payment_agent, query, "payments")


@tool
def shipping_agent_tool(query: str) -> str:
    """
    Use this for anything related to shipping and delivery: shipping
    methods, shipping cost, tracking a shipment, estimated delivery
    time, or reporting a delivery issue.

    Input:
    The user's request, in their own words.
    """
    return _safe_invoke(shipping_agent, query, "shipping")


# ─────────────────────────────────────────────
# Router Agent
# ─────────────────────────────────────────────

router_tools = [
    product_agent_tool,
    order_agent_tool,
    customer_agent_tool,
    payment_agent_tool,
    shipping_agent_tool,
]

ROUTER_RECURSION_LIMIT = 10

router_agent = create_agent(
    model=llm,
    tools=router_tools,
    system_prompt=(
        "You are a smart shopping assistant for an online store. "
        "Your job is to analyze the user's request and route it to the "
        "correct specialized tool: products, orders, customer info, "
        "payments, or shipping.\n\n"
        "Always pick exactly ONE tool that matches the topic of the "
        "request, call it, and then give the user a clear final answer "
        "based on the tool's result.\n\n"
        "If the request does not relate to any of these 5 areas "
        "(e.g. a general question unrelated to the store), do NOT call "
        "any tool - just explain that this is outside your area of "
        "expertise.\n\n"
        "IMPORTANT: Always respond in English, regardless of what "
        "language the user writes in."
        "All prices are in Iranian Tomans (Toman). "
        "Always display prices with the unit 'Toman', for example: 50,000,000 Toman."
        "If the user wants to BUY a product but has not provided a product_id, "
        "ALWAYS call product_agent_tool FIRST to search and find the product, "
        "then call order_agent_tool with the product_id from the search result. "
        "Never call order_agent_tool for a purchase without a known product_id.\n\n"
    )
)


# ─────────────────────────────────────────────
# Main entry point for external use
# ─────────────────────────────────────────────

def run_router(query: str, debug: bool = True) -> str:
    try:
        response = router_agent.invoke(
            {"messages": [{"role": "user", "content": query}]},
            config={"recursion_limit": ROUTER_RECURSION_LIMIT}
        )
    except GraphRecursionError:
        if debug:
            print(f"\n⚠️ Router recursion limit hit for query: {query}\n")
        return (
            "Sorry, I couldn't process your request correctly "
            "(too many attempts). Please try asking your question "
            "more simply or clearly."
        )

    if debug:
        print("\n" + "=" * 60)
        print(f"User input: {query}")
        print("=" * 60)
        for i, msg in enumerate(response["messages"]):
            msg_type = type(msg).__name__
            print(f"\n[{i}] Message type: {msg_type}")

            tool_calls = getattr(msg, "tool_calls", None)
            if tool_calls:
                for tc in tool_calls:
                    print(f"    🔧 Tool Call: {tc.get('name')} | Args: {tc.get('args')}")

            content = getattr(msg, "content", None)
            if content:
                print(f"    💬 Content: {content}")

            name = getattr(msg, "name", None)
            if name:
                print(f"    📦 Tool name (in response): {name}")
        print("=" * 60 + "\n")

    return str(response["messages"][-1].content)


if __name__ == "__main__":
    result = run_router("I want a gaming laptop, reasonably priced")
    print(result)