from langchain.tools import tool
import requests


BASE_URL = "http://127.0.0.1:8000"



@tool
def get_customer_profile(customer_id: int):
    """
    Get a customer's profile information.

    Use this when the user asks about their account info
    (name, email, phone, etc).

    Input:
    customer_id

    Output:
    Customer name, email, phone, and other profile details
    """

    response = requests.get(
        f"{BASE_URL}/customers/{customer_id}"
    )

    return response.json()



@tool
def update_customer_profile(
    customer_id: int,
    name: str
):
    """
    Update a customer's profile information.

    Use this when the customer wants to change their account details.

    Input:
    customer_id, new name

    Output:
    Update confirmation
    """

    response = requests.put(
        f"{BASE_URL}/customers/{customer_id}",
        json={
            "name": name
        }
    )

    return response.json()




@tool
def get_customer_address(customer_id: int):
    """
    Get the addresses saved on a customer's account.

    Use this when the customer wants to check their saved
    shipping addresses.

    Input:
    customer_id
    """

    response = requests.get(
        f"{BASE_URL}/customers/{customer_id}/addresses"
    )

    return response.json()




@tool
def add_customer_address(
    customer_id: int,
    address: str,
    city: str = ""
):
    """
    Add a new address to a customer's account.

    Input:
    customer_id, address (street), city (optional)

    Output:
    Confirmation of the saved address
    """

    response = requests.post(
        f"{BASE_URL}/customers/{customer_id}/addresses",
        json={
            "street": address,
            "city": city
        }
    )

    return response.json()




@tool
def get_purchase_history(customer_id: int):
    """
    Get a customer's purchase history.

    Use this when the customer wants to see their list of
    past purchases.

    Input:
    customer_id
    """

    response = requests.get(
        f"{BASE_URL}/customers/{customer_id}/purchases"
    )

    return response.json()




customer_tools = [

    get_customer_profile,

    update_customer_profile,

    get_customer_address,

    add_customer_address,

    get_purchase_history

]