package tn.enis.smartorder.generated;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;
import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.entity.OrderStatus;
import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.exception.InsufficientStockException;
import tn.enis.smartorder.exception.PaymentFailedException;
import tn.enis.smartorder.exception.ResourceNotFoundException;
import tn.enis.smartorder.repository.OrderRepository;
import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.service.OrderService;
import tn.enis.smartorder.client.PaymentClient;
import tn.enis.smartorder.client.NotificationClient;
import tn.enis.smartorder.support.IntegrationTestBase;

import java.math.BigDecimal;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

public class OrderServiceGeneratedIT extends IntegrationTestBase {

    @Autowired
    private OrderService orderService;

    @Autowired
    private ProductRepository productRepository;

    @Autowired
    private OrderRepository orderRepository;

    @MockBean
    private PaymentClient paymentClient;

    @MockBean
    private NotificationClient notificationClient;

    @BeforeEach
    void cleanDatabase() {
        // Delete orders before products as required
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    private Product createProduct(String name, BigDecimal price, int stock) {
        Product p = Product.builder()
                .name(name)
                .price(price)
                .stock(stock)
                .build();
        return productRepository.save(p);
    }

    @Test
    void testCreateOrderSuccess() {
        Product product = createProduct("Widget", new BigDecimal("15.00"), 10);
        int quantity = 3;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(expectedTotal)).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        Order order = orderService.createOrder(product.getId(), quantity);

        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(expectedTotal, order.getTotal());
        assertEquals(7, productRepository.findById(product.getId()).orElseThrow().getStock());
        assertEquals(1, orderRepository.count());

        // Verify payment amount
        ArgumentCaptor<BigDecimal> paymentCaptor = ArgumentCaptor.forClass(BigDecimal.class);
        verify(paymentClient, times(1)).pay(paymentCaptor.capture());
        assertEquals(0, expectedTotal.compareTo(paymentCaptor.getValue()));

        // Verify notification sent exactly once with the saved order
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void testCreateOrderInsufficientStock() {
        Product product = createProduct("Gadget", new BigDecimal("20.00"), 5);
        int quantity = 8; // exceeds stock

        InsufficientStockException ex = assertThrows(InsufficientStockException.class, () ->
                orderService.createOrder(product.getId(), quantity)
        );
        assertTrue(ex.getMessage().contains("Insufficient stock"));

        // No order persisted, stock unchanged
        assertEquals(0, orderRepository.count());
        assertEquals(5, productRepository.findById(product.getId()).orElseThrow().getStock());

        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }

    @Test
    void testCreateOrderPaymentRejected() {
        Product product = createProduct("Thing", new BigDecimal("30.00"), 10);
        int quantity = 2;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(total)).thenReturn(false);

        PaymentFailedException ex = assertThrows(PaymentFailedException.class, () ->
                orderService.createOrder(product.getId(), quantity)
        );
        assertTrue(ex.getMessage().contains("Payment was rejected"));

        // Order not saved, stock unchanged
        assertEquals(0, orderRepository.count());
        assertEquals(10, productRepository.findById(product.getId()).orElseThrow().getStock());

        verify(paymentClient, times(1)).pay(total);
        verifyNoInteractions(notificationClient);
    }

    @Test
    void testCreateOrderInvalidQuantityZero() {
        Product product = createProduct("Zero", new BigDecimal("5.00"), 10);
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class, () ->
                orderService.createOrder(product.getId(), 0)
        );
        assertTrue(ex.getMessage().contains("Quantity must be positive"));

        assertEquals(0, orderRepository.count());
        assertEquals(10, productRepository.findById(product.getId()).orElseThrow().getStock());
        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }

    @Test
    void testCreateOrderInvalidQuantityNegative() {
        Product product = createProduct("Neg", new BigDecimal("5.00"), 10);
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class, () ->
                orderService.createOrder(product.getId(), -3)
        );
        assertTrue(ex.getMessage().contains("Quantity must be positive"));

        assertEquals(0, orderRepository.count());
        assertEquals(10, productRepository.findById(product.getId()).orElseThrow().getStock());
        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }

    @Test
    void testCreateOrderProductNotFound() {
        Long nonExistingId = 9999L;
        ResourceNotFoundException ex = assertThrows(ResourceNotFoundException.class, () ->
                orderService.createOrder(nonExistingId, 1)
        );
        assertTrue(ex.getMessage().contains("Product not found"));

        assertEquals(0, orderRepository.count());
        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }

    @Test
    void testCreateOrderExactStock() {
        Product product = createProduct("Exact", new BigDecimal("12.50"), 4);
        int quantity = 4;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(total)).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        Order order = orderService.createOrder(product.getId(), quantity);
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(0, productRepository.findById(product.getId()).orElseThrow().getStock());
        assertEquals(1, orderRepository.count());
        verify(paymentClient, times(1)).pay(total);
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void testTransactionRollbackOnNotificationFailure() {
        Product product = createProduct("Rollback", new BigDecimal("9.99"), 5);
        int quantity = 2;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(total)).thenReturn(true);
        doThrow(new RuntimeException("Notification failure"))
                .when(notificationClient).sendConfirmation(any(Order.class));

        RuntimeException ex = assertThrows(RuntimeException.class, () ->
                orderService.createOrder(product.getId(), quantity)
        );
        assertTrue(ex.getMessage().contains("Notification failure"));

        // Transaction should have rolled back: no order, stock unchanged
        assertEquals(0, orderRepository.count());
        assertEquals(5, productRepository.findById(product.getId()).orElseThrow().getStock());
        verify(paymentClient, times(1)).pay(total);
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));
    }
}
