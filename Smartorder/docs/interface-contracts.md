
# SmartOrder Interface Contracts

## OrderService

Method:
Order createOrder(Long productId, int quantity)

Responsibilities:
- Validate the quantity.
- Retrieve the product.
- Verify stock availability.
- Calculate the total price.
- Process payment.
- Update stock.
- Persist the order.
- Send confirmation.

Exceptions:
- IllegalArgumentException
- ResourceNotFoundException
- InsufficientStockException
- PaymentFailedException

## PaymentClient

Method:
boolean pay(BigDecimal amount)

Contract:
- Amount is expressed in TND.
- Amount must be strictly positive.
- true means payment accepted.
- false means payment rejected.

## NotificationClient

Method:
void sendConfirmation(Order order)

Contract:
- The order must have a generated ID.
- The order status must be CONFIRMED.
- Called exactly once for a successful order.
- Not called for rejected orders.

## StockService

Methods:
void checkStock(Product product, int quantity)
void decreaseStock(Product product, int quantity)

Contract:
- Quantity must be strictly positive.
- Stock must never become negative.
- Insufficient stock raises an exception.
