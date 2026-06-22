import asyncio
import sys
import os

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_THIS_DIR)

sys.path.append(_PROJECT_ROOT)
sys.path.append(_THIS_DIR)

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from registry_loader import load_registry
from agents.router_agent import run_router
from fake_database import (
    products, categories, brands, inventory,
    customers, addresses, orders, order_items,
    payments, coupons, shipments,
    CURRENCY_CODE
)

app = FastAPI(title="AI Shopping Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


import json
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

PRICE_FIELDS = {"price", "total", "amount", "cost", "discount_amount", "new_total"}

def _tag_prices(obj):
    """Recursively walk a JSON-decoded object and append currency to numeric price fields."""
    if isinstance(obj, dict):
        return {
            k: (f"{v:,} {CURRENCY_CODE}" if k in PRICE_FIELDS and isinstance(v, (int, float)) else _tag_prices(v))
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [_tag_prices(item) for item in obj]
    return obj

class CurrencyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        if "application/json" in response.headers.get("content-type", ""):
            body = b""
            async for chunk in response.body_iterator:
                body += chunk
            try:
                data = json.loads(body)
                data = _tag_prices(data)
                new_body = json.dumps(data, ensure_ascii=False).encode("utf-8")
                headers = dict(response.headers)
                headers["content-length"] = str(len(new_body))
                return Response(
                    content=new_body,
                    status_code=response.status_code,
                    headers=headers,
                    media_type="application/json"
                )
            except Exception:
                return Response(
                    content=body,
                    status_code=response.status_code,
                    headers=dict(response.headers),
                    media_type=response.media_type
                )
        return response

app.add_middleware(CurrencyMiddleware)

apis = load_registry()

carts = {}          # customer_id -> [{"item_id", "product_id", "quantity"}]
wishlists = {}      # customer_id -> [product_id]
support_tickets = []
reviews = []
return_requests = []


class ChatRequest(BaseModel):
    message: str


@app.post("/chat")
async def chat(req: ChatRequest):
    answer = await asyncio.to_thread(run_router, req.message)
    return {"answer": answer}


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def find_product(product_id: int):
    return next((p for p in products if p["id"] == product_id), None)

def find_order(order_id: int):
    return next((o for o in orders if o["id"] == order_id), None)

def find_customer(customer_id: int):
    return next((c for c in customers if c["id"] == customer_id), None)

def find_payment(payment_id: int):
    return next((p for p in payments if p["id"] == payment_id), None)

def find_shipment_by_order(order_id: int):
    return next((s for s in shipments if s["order_id"] == order_id), None)

def with_currency(obj: dict, fields: list = None) -> dict:
    """Add currency label to all price/amount/total fields in a dict."""
    if fields is None:
        fields = ["price", "amount", "total", "cost", "discount_amount", "new_total"]
    result = dict(obj)
    for field in fields:
        if field in result and isinstance(result[field], (int, float)):
            result[field] = f"{result[field]:,} {CURRENCY_CODE}"
    return result


# ─────────────────────────────────────────────
# Root
# ─────────────────────────────────────────────

@app.get("/")
def home():
    return {"message": "Mock Shopping API Running"}


# ═══════════════════════════════════════════════
# PRODUCT ENDPOINTS
# ═══════════════════════════════════════════════

@app.get("/products/search")
def search_product(keyword: str = "", category: str = None, brand: str = None):
    # Split keyword into individual words and require ALL of them to appear
    # in the product name (case-insensitive). This way "Asus laptop" matches
    # "Asus Gaming Laptop" because both "asus" and "laptop" are present.
    words = keyword.lower().split() if keyword else []
    result = [
        p for p in products
        if all(w in p["name"].lower() for w in words)
        and (category is None or p["category"].lower() == category.lower())
        and (brand is None or p["brand"].lower() == brand.lower())
    ]
    return {"data": result}


@app.get("/products/filter")
def filter_products(
    category: str = None,
    min_price: int = None,
    max_price: int = None,
    rating: float = None
):
    result = products[:]
    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]
    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    if rating is not None:
        result = [p for p in result if p["rating"] >= rating]
    return {"data": result}


@app.get("/products/categories")
def get_categories(parent_category: str = None):
    return {"data": categories}


@app.get("/products/brands")
def get_brands(category: str = None):
    if category:
        filtered = [p["brand"] for p in products if p["category"].lower() == category.lower()]
        return {"data": list(set(filtered))}
    return {"data": brands}


@app.get("/products/recommendations")
def get_recommendations(customer_id: int, product_id: int = None):
    # پیشنهاد بر اساس بالاترین rating
    recommended = sorted(products, key=lambda x: x["rating"], reverse=True)[:3]
    return {"data": recommended}


@app.get("/products/new-arrivals")
def get_new_arrivals(category: str = None, limit: int = 5):
    result = products[-limit:]
    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]
    return {"data": result}


@app.get("/products/bestsellers")
def get_bestsellers(category: str = None, period: str = None):
    result = sorted(products, key=lambda x: x["rating"], reverse=True)
    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]
    return {"data": result[:5]}


@app.get("/products/discounts")
def get_discounted_products(category: str = None, min_discount_percent: int = 0):
    # در fake db تخفیف نداریم، برگشت لیست خالی با پیام
    return {"data": [], "message": "No active discounts at the moment"}


@app.get("/products/compare")
def compare_products(product_ids: str):
    ids = [int(i) for i in product_ids.split(",")]
    result = [find_product(pid) for pid in ids if find_product(pid)]
    return {"data": result}


@app.get("/products/{product_id}")
def get_product_detail(product_id: int):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"data": product}


@app.get("/products/{product_id}/stock")
def check_stock(product_id: int, warehouse_id: str = None):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    inv = next((i for i in inventory if i["product_id"] == product_id), None)
    return {
        "data": {
            "product_id": product_id,
            "quantity": product["stock"],
            "available": product["stock"] > 0,
            "warehouse": inv["warehouse"] if inv else "Unknown"
        }
    }


@app.get("/products/{product_id}/reviews")
def get_product_reviews(product_id: int, page: int = 1, limit: int = 10):
    product_reviews = [r for r in reviews if r["product_id"] == product_id]
    avg = sum(r["rating"] for r in product_reviews) / len(product_reviews) if product_reviews else 0
    return {"data": product_reviews, "average_rating": avg}


@app.post("/products/{product_id}/reviews")
async def add_product_review(product_id: int, request: Request):
    body = await request.json()
    review = {
        "id": len(reviews) + 1,
        "product_id": product_id,
        "customer_id": body.get("customer_id"),
        "rating": body.get("rating"),
        "comment": body.get("comment")
    }
    reviews.append(review)
    return {"data": review, "status": "success"}


@app.get("/products/{product_id}/related")
def get_related_products(product_id: int):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    related = [p for p in products if p["category"] == product["category"] and p["id"] != product_id]
    return {"data": related}


@app.post("/products/wishlist")
async def update_product_wishlist(request: Request):
    body = await request.json()
    customer_id = body.get("customer_id")
    product_id = body.get("product_id")
    action = body.get("action", "add")  # add | remove

    if customer_id not in wishlists:
        wishlists[customer_id] = []

    if action == "add" and product_id not in wishlists[customer_id]:
        wishlists[customer_id].append(product_id)
    elif action == "remove" and product_id in wishlists[customer_id]:
        wishlists[customer_id].remove(product_id)

    return {"data": wishlists[customer_id], "status": "updated"}


# ═══════════════════════════════════════════════
# ORDER ENDPOINTS
# ═══════════════════════════════════════════════

@app.post("/orders")
async def create_order(request: Request):
    body = await request.json()
    new_order = {
        "id": 1000 + len(orders) + 1,
        "customer_id": body.get("customer_id"),
        "product_ids": body.get("product_ids", []),
        "quantities": body.get("quantities", []),
        "address_id": body.get("address_id"),
        "status": "pending",
        "total": 0
    }
    # محاسبه مجموع
    total = 0
    for pid, qty in zip(new_order["product_ids"], new_order["quantities"]):
        p = find_product(pid)
        if p:
            total += p["price"] * qty
    new_order["total"] = total
    orders.append(new_order)
    return {"data": new_order}


@app.get("/orders/history")
def get_order_history(customer_id: int, page: int = 1, limit: int = 10):
    customer_orders = [o for o in orders if o["customer_id"] == customer_id]
    return {"data": customer_orders}


@app.get("/cart")
def get_cart(customer_id: int):
    cart = carts.get(customer_id, [])
    total = 0
    for item in cart:
        p = find_product(item["product_id"])
        if p:
            total += p["price"] * item["quantity"]
    return {"data": cart, "total": total}


@app.post("/cart/items")
async def add_to_cart(request: Request):
    body = await request.json()
    customer_id = body.get("customer_id")
    product_id = body.get("product_id")
    quantity = body.get("quantity", 1)

    if customer_id not in carts:
        carts[customer_id] = []

    existing = next((i for i in carts[customer_id] if i["product_id"] == product_id), None)
    if existing:
        existing["quantity"] += quantity
    else:
        item_id = len(carts[customer_id]) + 1
        carts[customer_id].append({"item_id": item_id, "product_id": product_id, "quantity": quantity})

    return {"data": carts[customer_id], "status": "updated"}


@app.delete("/cart/items/{item_id}")
def remove_from_cart(item_id: int, customer_id: int):
    if customer_id in carts:
        carts[customer_id] = [i for i in carts[customer_id] if i["item_id"] != item_id]
    return {"data": carts.get(customer_id, []), "status": "updated"}


@app.put("/cart/items/{item_id}")
async def update_cart_quantity(item_id: int, request: Request):
    body = await request.json()
    customer_id = body.get("customer_id")
    new_quantity = body.get("new_quantity")

    if customer_id in carts:
        for item in carts[customer_id]:
            if item["item_id"] == item_id:
                item["quantity"] = new_quantity
                return {"data": item, "status": "updated"}

    raise HTTPException(status_code=404, detail="Cart item not found")


@app.get("/orders/{order_id}")
def get_order_detail(order_id: int):
    order = find_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    items = [i for i in order_items if i["order_id"] == order_id]
    return {"data": {**order, "items": items}}


@app.get("/orders/{order_id}/status")
def get_order_status(order_id: int):
    order = find_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"data": {"order_id": order_id, "status": order["status"]}}


@app.get("/orders/{order_id}/track")
def track_order(order_id: int):
    shipment = find_shipment_by_order(order_id)
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return {
        "data": {
            "order_id": order_id,
            "tracking_id": shipment["tracking_id"],
            "status": shipment["status"],
            "events": [
                {"event": "Order placed", "location": "Warehouse"},
                {"event": shipment["status"], "location": "In transit"}
            ]
        }
    }


@app.put("/orders/{order_id}/cancel")
async def cancel_order(order_id: int, request: Request):
    order = find_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order["status"] in ("shipping", "completed"):
        return {"status": "failed", "message": "Cannot cancel order in current status"}
    order["status"] = "cancelled"
    return {"data": order, "status": "cancelled", "refund_info": "Refund will be processed in 3-5 days"}


@app.post("/orders/{order_id}/return")
async def return_order(order_id: int, request: Request):
    body = await request.json()
    return_req = {
        "id": len(return_requests) + 1,
        "order_id": order_id,
        "items": body.get("items", []),
        "reason": body.get("reason"),
        "return_method": body.get("return_method"),
        "status": "pending"
    }
    return_requests.append(return_req)
    return {"data": return_req, "instructions": "Pack items and drop at nearest post office"}


@app.get("/orders/{order_id}/return/status")
def get_order_return_status(order_id: int, return_id: int = None):
    req = next((r for r in return_requests if r["order_id"] == order_id), None)
    if not req:
        raise HTTPException(status_code=404, detail="Return request not found")
    return {"data": req}


@app.put("/orders/{order_id}/address")
async def update_order_address(order_id: int, request: Request):
    body = await request.json()
    order = find_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order["address_id"] = body.get("new_address_id")
    return {"data": order, "status": "updated"}


@app.post("/orders/{order_id}/reorder")
async def reorder(order_id: int, request: Request):
    body = await request.json()
    original = find_order(order_id)
    if not original:
        raise HTTPException(status_code=404, detail="Order not found")
    new_order = {**original, "id": 1000 + len(orders) + 1, "status": "pending"}
    orders.append(new_order)
    return {"data": new_order}


@app.get("/orders/{order_id}/invoice")
def get_order_invoice(order_id: int):
    order = find_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {
        "data": {
            "order_id": order_id,
            "total": order["total"],
            "invoice_url": f"/invoices/{order_id}.pdf",
            "status": "ready"
        }
    }


# ═══════════════════════════════════════════════
# CUSTOMER ENDPOINTS
# ═══════════════════════════════════════════════

@app.get("/customers/{customer_id}")
def get_customer_profile(customer_id: int):
    customer = find_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"data": customer}


@app.put("/customers/{customer_id}")
async def update_customer_info(customer_id: int, request: Request):
    body = await request.json()
    customer = find_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    customer.update({k: v for k, v in body.items() if k in ("name", "email", "phone")})
    return {"data": customer, "status": "updated"}


@app.delete("/customers/{customer_id}")
async def delete_customer_account(customer_id: int, request: Request):
    body = await request.json()
    customer = find_customer(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    customers.remove(customer)
    return {"status": "deleted", "message": "Account deleted successfully"}


@app.get("/customers/{customer_id}/addresses")
def get_customer_addresses(customer_id: int):
    customer_addresses = [a for a in addresses if a["customer_id"] == customer_id]
    return {"data": customer_addresses}


@app.post("/customers/{customer_id}/addresses")
async def add_address(customer_id: int, request: Request):
    body = await request.json()
    new_address = {
        "id": len(addresses) + 1,
        "customer_id": customer_id,
        "city": body.get("city"),
        "address": body.get("street"),
        "state": body.get("state"),
        "zip": body.get("zip"),
        "country": body.get("country", "Iran")
    }
    addresses.append(new_address)
    return {"data": new_address, "status": "created"}


@app.delete("/customers/{customer_id}/addresses/{address_id}")
def delete_address(customer_id: int, address_id: int):
    addr = next((a for a in addresses if a["id"] == address_id and a["customer_id"] == customer_id), None)
    if not addr:
        raise HTTPException(status_code=404, detail="Address not found")
    addresses.remove(addr)
    return {"status": "deleted"}


@app.get("/customers/{customer_id}/purchases")
def get_purchase_history(customer_id: int, page: int = 1, limit: int = 10):
    customer_orders = [o for o in orders if o["customer_id"] == customer_id]
    return {"data": customer_orders}


@app.post("/customers/{customer_id}/support")
async def create_support_ticket(customer_id: int, request: Request):
    body = await request.json()
    ticket = {
        "id": len(support_tickets) + 1,
        "customer_id": customer_id,
        "subject": body.get("subject"),
        "message": body.get("message"),
        "order_id": body.get("order_id"),
        "status": "open"
    }
    support_tickets.append(ticket)
    return {"data": ticket}


@app.get("/customers/{customer_id}/support")
def get_support_tickets(customer_id: int):
    tickets = [t for t in support_tickets if t["customer_id"] == customer_id]
    return {"data": tickets}


@app.put("/customers/{customer_id}/notifications")
async def update_notification_preferences(customer_id: int, request: Request):
    body = await request.json()
    return {"data": body, "status": "updated"}


# ═══════════════════════════════════════════════
# PAYMENT ENDPOINTS
# ═══════════════════════════════════════════════

@app.post("/payments")
async def create_payment(request: Request):
    body = await request.json()
    order = find_order(body.get("order_id"))
    new_payment = {
        "id": 5000 + len(payments) + 1,
        "order_id": body.get("order_id"),
        "amount": body.get("amount", order["total"] if order else 0),
        "payment_method": body.get("payment_method"),
        "customer_id": body.get("customer_id"),
        "status": "success"
    }
    payments.append(new_payment)
    return {"data": new_payment}


@app.get("/payments/coupon/validate")
def validate_coupon(coupon_code: str, customer_id: int = None):
    coupon = next((c for c in coupons if c["code"] == coupon_code and c["active"]), None)
    if not coupon:
        return {"valid": False, "message": "Coupon not found or inactive"}
    return {"valid": True, "discount": coupon["discount"], "type": "percentage"}


@app.post("/payments/coupon")
async def apply_coupon(request: Request):
    body = await request.json()
    coupon_code = body.get("coupon_code")
    order_id = body.get("order_id")

    coupon = next((c for c in coupons if c["code"] == coupon_code and c["active"]), None)
    if not coupon:
        raise HTTPException(status_code=400, detail="Invalid or inactive coupon")

    order = find_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    discount_amount = int(order["total"] * coupon["discount"] / 100)
    new_total = order["total"] - discount_amount
    return {"data": {"discount_amount": discount_amount, "new_total": new_total, "discount_percent": coupon["discount"]}}


@app.get("/payments/methods")
def get_payment_methods(customer_id: int):
    return {"data": [{"id": 1, "type": "credit_card", "last4": "1234", "expiry": "12/26"}]}


@app.post("/payments/methods")
async def add_payment_method(request: Request):
    body = await request.json()
    method = {
        "id": 100,
        "customer_id": body.get("customer_id"),
        "method_type": body.get("method_type"),
        "last4": str(body.get("card_number", ""))[-4:],
        "expiry": body.get("expiry")
    }
    return {"data": method, "status": "saved"}


@app.delete("/payments/methods/{method_id}")
def delete_payment_method(method_id: int, customer_id: int):
    return {"status": "deleted"}


@app.get("/payments/refunds/{refund_id}")
def check_refund_status(refund_id: int):
    return {
        "data": {
            "refund_id": refund_id,
            "status": "processing",
            "expected_date": "3-5 business days"
        }
    }


@app.get("/payments/{payment_id}/status")
def check_payment_status(payment_id: int):
    payment = find_payment(payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return {"data": payment}


@app.post("/payments/{payment_id}/refund")
async def request_refund(payment_id: int, request: Request):
    body = await request.json()
    payment = find_payment(payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    refund = {
        "id": len(return_requests) + 1,
        "payment_id": payment_id,
        "amount": body.get("amount", payment["amount"]),
        "reason": body.get("reason"),
        "status": "processing"
    }
    return {"data": refund}


@app.get("/payments/{payment_id}/invoice")
def get_invoice(payment_id: int):
    payment = find_payment(payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return {
        "data": {
            "payment_id": payment_id,
            "invoice_url": f"/invoices/payment_{payment_id}.pdf",
            "amount": payment["amount"],
            "status": payment["status"]
        }
    }


# ═══════════════════════════════════════════════
# SHIPPING ENDPOINTS
# ═══════════════════════════════════════════════

SHIPPING_METHODS = [
    {"id": 1, "name": "Standard", "days": 5, "price": 50000},
    {"id": 2, "name": "Express", "days": 2, "price": 150000},
    {"id": 3, "name": "Economy", "days": 10, "price": 20000},
]

@app.get("/shipping/methods")
def get_shipping_methods(destination_zip: str = None, total_weight: float = None):
    return {"data": SHIPPING_METHODS}


@app.get("/shipping/cost")
def calculate_shipping_cost(
    origin_zip: str = None,
    destination_zip: str = None,
    weight: float = 1.0,
    dimensions: str = None
):
    base = 50000
    cost = base + int(weight * 10000)
    return {"data": {"cost": cost, "estimated_days": 5, "currency": "IRR"}}


@app.get("/shipping/track/{tracking_number}")
def track_shipment(tracking_number: str):
    shipment = next((s for s in shipments if s["tracking_id"] == tracking_number), None)
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return {
        "data": {
            "tracking_number": tracking_number,
            "status": shipment["status"],
            "current_location": "Distribution Center",
            "events": [
                {"event": "Picked up", "location": "Warehouse", "time": "2024-01-01 10:00"},
                {"event": shipment["status"], "location": "In transit", "time": "2024-01-02 14:00"}
            ]
        }
    }


@app.get("/shipping/estimate")
def estimate_delivery_date(
    destination_zip: str = None,
    shipping_method: str = "standard",
    order_date: str = None
):
    days_map = {"standard": 5, "express": 2, "economy": 10}
    days = days_map.get(shipping_method.lower(), 5)
    return {"data": {"estimated_days": days, "shipping_method": shipping_method}}


@app.get("/shipping/zones")
def get_shipping_zones(country: str = None):
    zones = [
        {"zone": "Tehran", "methods": ["Standard", "Express", "Economy"]},
        {"zone": "Other cities", "methods": ["Standard", "Economy"]},
    ]
    return {"data": zones}


@app.post("/shipping")
async def create_shipment(request: Request):
    body = await request.json()
    import random, string
    tracking_number = "TR" + "".join(random.choices(string.digits, k=6))
    new_shipment = {
        "order_id": body.get("order_id"),
        "tracking_id": tracking_number,
        "status": "Pending pickup",
        "shipping_method_id": body.get("shipping_method_id")
    }
    shipments.append(new_shipment)
    return {"data": new_shipment}


@app.get("/shipping/{shipment_id}/delivery-status")
def get_delivery_status(shipment_id: int):
    shipment = next((s for s in shipments if s.get("id") == shipment_id), None)
    if not shipment:
        return {"data": {"shipment_id": shipment_id, "status": "In transit", "delivered_at": None}}
    return {"data": shipment}


@app.put("/shipping/{shipment_id}/address")
async def update_shipment_address(shipment_id: int, request: Request):
    body = await request.json()
    return {"data": {"shipment_id": shipment_id, "new_address_id": body.get("new_address_id")}, "status": "updated"}


@app.post("/shipping/{shipment_id}/issue")
async def report_delivery_issue(shipment_id: int, request: Request):
    body = await request.json()
    ticket = {
        "id": len(support_tickets) + 1,
        "shipment_id": shipment_id,
        "issue_type": body.get("issue_type"),
        "description": body.get("description"),
        "status": "open"
    }
    support_tickets.append(ticket)
    return {"data": ticket, "resolution_options": ["Redeliver", "Refund", "Investigate"]}


@app.post("/shipping/return-label")
async def get_return_shipment_label(request: Request):
    body = await request.json()
    return {
        "data": {
            "order_id": body.get("order_id"),
            "label_url": f"/labels/return_{body.get('order_id')}.pdf",
            "barcode": "RTN" + str(body.get("order_id"))
        }
    }