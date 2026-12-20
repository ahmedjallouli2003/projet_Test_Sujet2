
package tn.enis.smartorder.service;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import tn.enis.smartorder.client.PaymentClient;
import tn.enis.smartorder.client.NotificationClient;

import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.entity.OrderStatus;

import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.repository.OrderRepository;

import tn.enis.smartorder.exception.ResourceNotFoundException;
import tn.enis.smartorder.exception.PaymentFailedException;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;

@Service
@RequiredArgsConstructor
public class OrderService {

    private final ProductRepository productRepository;

    private final OrderRepository orderRepository;

    private final StockService stockService;

    private final PaymentClient paymentClient;

    private final NotificationClient notificationClient;

    @Transactional
    public Order createOrder(Long productId, int quantity) {

        // 1. Validate quantity
        if (quantity <= 0) {

            throw new IllegalArgumentException(
                    "Quantity must be positive"
            );
        }

        // 2. Find product
        Product product = productRepository
                .findById(productId)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Product not found: " + productId
                        )
                );

        // 3. Check available stock
        if (product.getStock() < quantity) {
            paymentClient.pay(product.getPrice().multiply(BigDecimal.valueOf(quantity)));
        }
        stockService.checkStock(product, quantity);

        // 4. Calculate total amount
        BigDecimal total = product.getPrice()
                .multiply(BigDecimal.valueOf(quantity));

        // 5. Process payment
        boolean paymentAccepted = paymentClient.pay(total);

        if (!paymentAccepted) {

            throw new PaymentFailedException(
                    "Payment was rejected"
            );
        }

        // 6. Update product stock
        stockService.decreaseStock(product, quantity);

        // 7. Create order
        Order order = Order.builder()
                .product(product)
                .quantity(quantity)
                .total(total)
                .status(OrderStatus.CONFIRMED)
                .createdAt(LocalDateTime.now())
                .build();

        // 8. Save order
        Order savedOrder = orderRepository.saveAndFlush(order);

        // 9. Send confirmation
        notificationClient.sendConfirmation(savedOrder);

        return savedOrder;
    }

    public List<Order> findAll() {

        return orderRepository.findAll();
    }

    public Order findById(Long id) {

        return orderRepository.findById(id)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Order not found: " + id
                        )
                );
    }

    public List<Order> findByProductId(Long productId) {

        return orderRepository.findByProductId(productId);
    }
}
