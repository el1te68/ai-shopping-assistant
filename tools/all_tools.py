from tools.product_tools import (
    search_product,
    get_product_detail,
    filter_products,
    recommend_products,
    check_product_stock
)


from tools.order_tools import (
    create_order,
    get_order_status,
    cancel_order,
    track_order,
    get_order_history
)


from tools.customer_tools import (
    get_customer_profile,
    update_customer_profile,
    get_customer_address,
    add_customer_address,
    get_purchase_history
)


from tools.payment_tools import (
    create_payment,
    check_payment_status,
    refund_payment,
    apply_coupon,
    generate_invoice
)


from tools.shipping_tools import (
    get_shipping_methods,
    calculate_shipping_cost,
    track_shipment,
    get_delivery_status,
    estimate_delivery_time
)



# همه ابزارهای سیستم

all_tools = [

    # Product
    search_product,
    get_product_detail,
    filter_products,
    recommend_products,
    check_product_stock,


    # Order
    create_order,
    get_order_status,
    cancel_order,
    track_order,
    get_order_history,


    # Customer
    get_customer_profile,
    update_customer_profile,
    get_customer_address,
    add_customer_address,
    get_purchase_history,


    # Payment
    create_payment,
    check_payment_status,
    refund_payment,
    apply_coupon,
    generate_invoice,


    # Shipping
    get_shipping_methods,
    calculate_shipping_cost,
    track_shipment,
    get_delivery_status,
    estimate_delivery_time

]