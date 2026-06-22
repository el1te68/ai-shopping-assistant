from langchain.tools import tool
import requests


BASE_URL = "http://127.0.0.1:8000"



@tool
def get_shipping_methods():
    """
    Get the available shipping methods.

    Use this when the user asks what shipping options are available.

    Output:
    List of shipping methods
    """

    response = requests.get(
        f"{BASE_URL}/shipping/methods"
    )

    return response.json()




@tool
def calculate_shipping_cost(
    destination_zip: str = "",
    weight: float = 1.0
):
    """
    Calculate the shipping cost to a destination.

    Use this when the user wants to know how much shipping
    will cost to a specific destination.

    Input:
    destination_zip (or city name), weight in kg (default 1)

    Output:
    Shipping cost
    """

    response = requests.get(
        f"{BASE_URL}/shipping/cost",
        params={
            "destination_zip": destination_zip,
            "weight": weight
        }
    )

    return response.json()




@tool
def track_shipment(
    tracking_id: str
):
    """
    Track a shipment using its tracking number.

    Use this when the customer has a tracking number and wants
    to know where their package is.

    Input:
    tracking_id

    Output:
    Shipment status
    """

    response = requests.get(
        f"{BASE_URL}/shipping/track/{tracking_id}"
    )

    return response.json()




@tool
def get_delivery_status(
    shipment_id: int
):
    """
    Get the delivery status of a shipment.

    Use this when the customer asks if their order has arrived.

    Input:
    shipment_id

    Output:
    Delivery status
    """

    response = requests.get(
        f"{BASE_URL}/shipping/{shipment_id}/delivery-status"
    )

    return response.json()




@tool
def estimate_delivery_time(
    destination_zip: str = "",
    shipping_method: str = "standard"
):
    """
    Estimate how long delivery will take.

    Use this when the user asks how many days it will take
    to receive their order.

    Input:
    destination_zip (or city name), shipping_method (standard / express / economy)

    Output:
    Estimated delivery time
    """

    response = requests.get(
        f"{BASE_URL}/shipping/estimate",
        params={
            "destination_zip": destination_zip,
            "shipping_method": shipping_method
        }
    )

    return response.json()




shipping_tools = [

    get_shipping_methods,

    calculate_shipping_cost,

    track_shipment,

    get_delivery_status,

    estimate_delivery_time

]