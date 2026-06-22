from langchain.tools import tool
import requests


BASE_URL = "http://127.0.0.1:8000"



@tool
def search_product(keyword: str):
    """
    Search for products in the store by keyword.

    Use this when the user wants to find a product, search for an
    item, or mentions wanting a type of product (e.g. "I want a laptop",
    "show me phones", "do you have gaming mice").

    Input:
    Product name or keyword

    Output:
    List of matching products
    """

    response = requests.get(
        f"{BASE_URL}/products/search",
        params={
            "keyword": keyword
        }
    )

    return response.json()



@tool
def get_product_detail(product_id: int):
    """
    Get full details of a specific product.
    Includes name, price, category, brand, and stock.

    Use this when the user asks about a specific product by its ID.

    Input:
    product_id

    Output:
    Product details
    """

    response = requests.get(
        f"{BASE_URL}/products/{product_id}"
    )

    return response.json()



@tool
def filter_products(
    category: str = None,
    max_price: int = None
):
    """
    Filter products by category and/or price.

    Use this when the user has constraints like a category
    or a budget/price limit.

    Output:
    List of products matching the filters
    """

    response = requests.get(
        f"{BASE_URL}/products/filter",
        params={
            "category": category,
            "max_price": max_price
        }
    )

    return response.json()



@tool
def recommend_products(customer_id: int = 1):
    """
    Get recommended products for a customer.

    Use this when the user asks for a recommendation or
    "what's the best option" without a specific keyword.

    Input:
    customer_id (optional, defaults to 1)

    Output:
    Recommended products
    """

    response = requests.get(
        f"{BASE_URL}/products/recommendations",
        params={
            "customer_id": customer_id
        }
    )

    return response.json()



@tool
def check_product_stock(product_id: int):
    """
    Check whether a specific product is in stock, using its product_id.

    IMPORTANT: You must have a valid numeric product_id before calling
    this tool. If the user only gave you a product name (e.g. "iPhone 15"),
    call search_product first to find the correct product_id, then use
    that id here. Never guess or invent a product_id.

    Input:
    product_id (must be a real id from search results)
    """

    response = requests.get(
        f"{BASE_URL}/products/{product_id}/stock"
    )

    return response.json()



product_tools = [

    search_product,

    get_product_detail,

    filter_products,

    recommend_products,

    check_product_stock

]