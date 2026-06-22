# fake_database.py


# =========================
# Store Settings
# =========================

CURRENCY = "Tomans"
CURRENCY_CODE = "TMN"


# =========================
# Products
# =========================

products = [

    {
        "id": 1,
        "name": "Asus Gaming Laptop",
        "category": "Laptop",
        "brand": "Asus",
        "price": 50000000,
        "stock": 5,
        "rating": 4.7
    },


    {
        "id": 2,
        "name": "iPhone 15",
        "category": "Mobile",
        "brand": "Apple",
        "price": 70000000,
        "stock": 10,
        "rating": 4.9
    },


    {
        "id": 3,
        "name": "Samsung Monitor",
        "category": "Monitor",
        "brand": "Samsung",
        "price": 15000000,
        "stock": 0,
        "rating": 4.3
    },


    {
        "id": 4,
        "name": "Logitech Gaming Mouse",
        "category": "Accessory",
        "brand": "Logitech",
        "price": 3000000,
        "stock": 25,
        "rating": 4.5
    }

]



# =========================
# Categories
# =========================

categories = [

    {
        "id":1,
        "name":"Laptop"
    },

    {
        "id":2,
        "name":"Mobile"
    },

    {
        "id":3,
        "name":"Accessory"
    }

]



# =========================
# Brands
# =========================

brands = [

    "Asus",
    "Apple",
    "Samsung",
    "Logitech"

]



# =========================
# Inventory
# =========================

inventory = [

    {
        "product_id":1,
        "warehouse":"Tehran",
        "quantity":5
    },


    {
        "product_id":2,
        "warehouse":"Shiraz",
        "quantity":10
    },


    {
        "product_id":3,
        "warehouse":"Tabriz",
        "quantity":0
    }

]



# =========================
# Customers
# =========================

customers = [

    {
        "id":1,
        "name":"Ali Ahmadi",
        "email":"ali@test.com",
        "phone":"09120000000"
    },


    {
        "id":2,
        "name":"Sara Mohammadi",
        "email":"sara@test.com",
        "phone":"09121111111"
    }

]



# =========================
# Addresses
# =========================

addresses = [

    {
        "id":1,
        "customer_id":1,
        "city":"Tehran",
        "address":"Valiasr street"
    },


    {
        "id":2,
        "customer_id":2,
        "city":"Mashhad",
        "address":"Ahmadabad"
    }

]



# =========================
# Orders
# =========================

orders = [

    {
        "id":1001,
        "customer_id":1,
        "status":"shipping",
        "total":53000000
    },


    {
        "id":1002,
        "customer_id":2,
        "status":"completed",
        "total":70000000
    }

]



# =========================
# Order Items
# =========================

order_items = [

    {
        "order_id":1001,
        "product_id":1,
        "quantity":1
    },


    {
        "order_id":1001,
        "product_id":4,
        "quantity":1
    },


    {
        "order_id":1002,
        "product_id":2,
        "quantity":1
    }

]



# =========================
# Payments
# =========================

payments = [

    {
        "id":5001,
        "order_id":1001,
        "status":"success",
        "amount":53000000
    },


    {
        "id":5002,
        "order_id":1002,
        "status":"success",
        "amount":70000000
    }

]



# =========================
# Coupons
# =========================

coupons = [

    {
        "code":"OFF10",
        "discount":10,
        "active":True
    },


    {
        "code":"NEWUSER",
        "discount":15,
        "active":True
    }

]



# =========================
# Shipping
# =========================

shipments = [

    {
        "order_id":1001,
        "tracking_id":"TR123456",
        "status":"On the way"
    },


    {
        "order_id":1002,
        "tracking_id":"TR987654",
        "status":"Delivered"
    }

]