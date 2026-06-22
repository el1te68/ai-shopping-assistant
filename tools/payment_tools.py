from langchain.tools import tool
import requests


BASE_URL = "http://127.0.0.1:8000"



@tool
def create_payment(order_id: int):
    """
    Create a payment for an order.

    Use this when the customer is ready to pay for an order
    they already placed.

    Input:
    order_id

    Output:
    Payment details and status
    """

    response = requests.post(
        f"{BASE_URL}/payments",
        json={
            "order_id": order_id
        }
    )

    return response.json()




@tool
def check_payment_status(payment_id: int):
    """
    Check the status of a payment.

    Use this when the user wants to know if a payment was
    successful or not.

    Input:
    payment_id

    Output:
    Payment status
    """

    response = requests.get(
        f"{BASE_URL}/payments/{payment_id}/status"
    )

    return response.json()




@tool
def refund_payment(payment_id: int):
    """
    Request a refund for a payment.

    Use this when the customer asks for their money back.

    Input:
    payment_id

    Output:
    Refund status
    """

    response = requests.post(
        f"{BASE_URL}/payments/{payment_id}/refund",
        json={}
    )

    return response.json()




@tool
def apply_coupon(
    order_id: int,
    coupon_code: str
):
    """
    Apply a discount coupon code to an order.

    Use this when the customer mentions they have a coupon
    or discount code.

    Input:
    order_id, coupon_code

    Output:
    Final discounted total
    """

    response = requests.post(
        f"{BASE_URL}/payments/coupon",
        json={
            "order_id": order_id,
            "coupon_code": coupon_code
        }
    )

    return response.json()




@tool
def generate_invoice(payment_id: int):
    """
    Get the invoice for a payment.

    Use this when the customer requests a receipt or invoice.

    Input:
    payment_id

    Output:
    Invoice details
    """

    response = requests.get(
        f"{BASE_URL}/payments/{payment_id}/invoice"
    )

    return response.json()



payment_tools = [

    create_payment,

    check_payment_status,

    refund_payment,

    apply_coupon,

    generate_invoice

]