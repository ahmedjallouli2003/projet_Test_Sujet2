
# SmartOrder Functional Requirements

## REQ-01 - Successful order creation
A valid order must be saved in the database
with CONFIRMED status.

## REQ-02 - Stock update
The product stock must decrease by the
ordered quantity after a successful order.

## REQ-03 - Payment amount
The payment amount must equal the product
price multiplied by the ordered quantity.

## REQ-04 - Insufficient stock
An order must be rejected if the requested
quantity exceeds the available stock.

## REQ-05 - Payment rejection
If payment is rejected, no order must be
saved and the product stock must remain unchanged.

## REQ-06 - Invalid quantity
Zero and negative quantities must be rejected.

## REQ-07 - Product not found
An order for a nonexistent product must be rejected.

## REQ-08 - Notification
A successful order must trigger exactly one
confirmation notification.

## REQ-09 - Failed order
A rejected order must not trigger a confirmation.

## REQ-10 - Transaction rollback
A persistence failure must roll back database
modifications performed during order creation.

## REQ-11 - Exact stock
An order equal to the available stock must
succeed and reduce the stock to zero.

## REQ-12 - Payment interaction
Payment must not be called when the product
does not exist or the stock is insufficient.
