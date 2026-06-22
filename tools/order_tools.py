from langchain.tools import tool
import requests


BASE_URL = "http://127.0.0.1:8000"



@tool
def create_order(customer_id: int, product_id: int):
    """
    Create a new order for a customer.

    Use this ONLY when the user has explicitly decided to buy/purchase
    a SPECIFIC product they already identified (by product_id), and
    asks to place the order, checkout, or confirm a purchase.

    Do NOT use this tool for general product requests like
    "I want a laptop" or "show me phones" - those should go to the
    product search/recommendation tools instead. This tool is only
    for finalizing an order for a known product.

    Input:
    customer_id, product_id

    Output:
    The created order details
    """

    response = requests.post(
        f"{BASE_URL}/orders",
        json={
            "customer_id": customer_id,
            "product_ids": [product_id],
            "quantities": [1]
        }
    )

    return response.json()




@tool
def get_order_status(order_id: int):
    """
    Check the current status of an existing order.

    Use this when the customer asks things like:
    "Where is my order?" or "What's the status of order X?"

    Input:
    order_id

    Output:
    The order's current status
    """

    response = requests.get(
        f"{BASE_URL}/orders/{order_id}/status"
    )

    return response.json()




@tool
def cancel_order(order_id: int):
    """
    Cancel an existing order.

    Use this ONLY when the customer explicitly asks to cancel
    a specific order by its order_id.

    Input:
    order_id
    """

    response = requests.put(
        f"{BASE_URL}/orders/{order_id}/cancel",
        json={}
    )

    return response.json()




@tool
def track_order(order_id: int):
    """
    Track the shipment/delivery progress of an order.

    Input:
    order_id

    Output:
    Shipment tracking events and current status
    """

    response = requests.get(
        f"{BASE_URL}/orders/{order_id}/track"
    )

    return response.json()




@tool
def get_order_history(customer_id: int):
    """
    Get a customer's past order history.

    Input:
    customer_id

    Output:
    List of the customer's previous orders
    """

    response = requests.get(
        f"{BASE_URL}/orders/history",
        params={
            "customer_id": customer_id
        }
    )

    return response.json()


@tool
def get_cart(customer_id: int):
    """
    Get the current shopping cart contents for a customer.
    Use this when the user asks what is in their cart.
    Input: customer_id
    Output: List of cart items and total price
    """
    response = requests.get(
        f"{BASE_URL}/cart",
        params={"customer_id": customer_id}
    )
    return response.json()


@tool
def return_order(order_id: int, reason: str = "Not satisfied"):
    """
    Submit a return request for a delivered order.
    Use this ONLY when the user explicitly wants to RETURN
    a product they already received.
    Do NOT use this for cancellations (use cancel_order instead).
    Input: order_id, reason (optional)
    Output: Return request confirmation
    """
    response = requests.post(
        f"{BASE_URL}/orders/{order_id}/return",
        json={"reason": reason, "items": []}
    )
    return response.json()




order_tools = [

    create_order,

    get_order_status,

    cancel_order,

    track_order,

    get_order_history,

    get_cart,       
    return_order

]