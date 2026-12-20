package tn.enis.smartorder.generated;

import jakarta.transaction.Transactional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentMatcher;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import tn.enis.smartorder.client.NotificationClient;
import tn.enis.smartorder.client.PaymentClient;
import tn.enis.smartorder.dto.CreateProductRequest;
import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.entity.OrderStatus;
import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.exception.InsufficientStockException;
import tn.enis.smartorder.exception.PaymentFailedException;
import tn.enis.smartorder.exception.ResourceNotFoundException;
import tn.enis.smartorder.repository.OrderRepository;
import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.service.OrderService;
import tn.enis.smartorder.service.ProductService;
import tn.enis.smartorder.support.IntegrationTestBase;

import java.math.BigDecimal;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.*;

public class OrderServiceGeneratedIT extends IntegrationTestBase {

    @Autowired
    private OrderService orderService;

    @Autowired
    private ProductService productService;

    @Autowired
    private ProductRepository productRepository;

    @Autowired
    private OrderRepository orderRepository;

    @MockitoBean
    private PaymentClient paymentClient;

    @MockitoBean
    private NotificationClient notificationClient;

    @BeforeEach
    void cleanDatabase() {
        // Orders first, then products as required
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    private BigDecimal amountEquals(BigDecimal expected) {
        return argThat(actual ->
                actual != null && actual.compareTo(expected) == 0);
    }

    @Test
    void successfulOrderCreation() {
        // arrange
        Product product = productService.createProduct(
                new CreateProductRequest("Widget", new BigDecimal("10.00"), 100));
        final Long productId = product.getId();
        int quantity = 5;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);

        // act
        Order order = orderService.createOrder(productId, quantity);

        // assert order persistence and fields
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(quantity, order.getQuantity());
        assertEquals(0, expectedTotal.compareTo(order.getTotal()));
        Optional<Order> persisted = orderRepository.findById(order.getId());
        assertTrue(persisted.isPresent());

        // assert stock reduction
        Product updated = productRepository.findById(productId).orElseThrow();
        assertEquals(100 - quantity, updated.getStock());

        // verify external interactions
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void insufficientStock() {
        // arrange
        Product product = productService.createProduct(
                new CreateProductRequest("Gadget", new BigDecimal("15.00"), 3));
        final Long productId = product.getId();
        int quantity = 5;

        // act & assert
        assertThrows(InsufficientStockException.class, () -> orderService.createOrder(productId, quantity));

        // verify no external calls
        verifyNoInteractions(paymentClient, notificationClient);
        // stock unchanged
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(3, after.getStock());
        // no order persisted
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void rejectedPayment() {
        // arrange
        Product product = productService.createProduct(
                new CreateProductRequest("Device", new BigDecimal("20.00"), 50));
        final Long productId = product.getId();
        int quantity = 2;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(false);

        // act & assert
        assertThrows(PaymentFailedException.class, () -> orderService.createOrder(productId, quantity));

        // verify payment called, notification not called
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verifyNoInteractions(notificationClient);
        // stock unchanged
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(50, after.getStock());
        // no order persisted
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void zeroQuantity() {
        // arrange
        Product product = productService.createProduct(
                new CreateProductRequest("ZeroItem", new BigDecimal("5.00"), 10));
        final Long productId = product.getId();
        int quantity = 0;

        // act & assert
        assertThrows(IllegalArgumentException.class, () -> orderService.createOrder(productId, quantity));

        // verify no external interactions
        verifyNoInteractions(paymentClient, notificationClient);
        // stock unchanged
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(10, after.getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void negativeQuantity() {
        // arrange
        Product product = productService.createProduct(
                new CreateProductRequest("NegItem", new BigDecimal("7.00"), 10));
        final Long productId = product.getId();
        int quantity = -3;

        // act & assert
        assertThrows(IllegalArgumentException.class, () -> orderService.createOrder(productId, quantity));

        // verify no external interactions
        verifyNoInteractions(paymentClient, notificationClient);
        // stock unchanged
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(10, after.getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void missingProduct() {
        // arrange
        final Long productId = 999L; // non‑existent
        int quantity = 1;

        // act & assert
        assertThrows(ResourceNotFoundException.class, () -> orderService.createOrder(productId, quantity));

        // verify no external interactions
        verifyNoInteractions(paymentClient, notificationClient);
        // no orders persisted
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void exactStockBoundary() {
        // arrange
        Product product = productService.createProduct(
                new CreateProductRequest("Exact", new BigDecimal("12.50"), 8));
        final Long productId = product.getId();
        int quantity = 8;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);

        // act
        Order order = orderService.createOrder(productId, quantity);

        // assert order details
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(quantity, order.getQuantity());
        assertEquals(0, expectedTotal.compareTo(order.getTotal()));

        // stock should be zero
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(0, after.getStock());

        // verify interactions
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void notificationFailureAndRollback() {
        // arrange
        Product product = productService.createProduct(
                new CreateProductRequest("FailNotify", new BigDecimal("30.00"), 20));
        final Long productId = product.getId();
        int quantity = 5;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);
        doThrow(new RuntimeException("Notification failed"))
                .when(notificationClient).sendConfirmation(any(Order.class));

        // act & assert
        RuntimeException ex = assertThrows(RuntimeException.class, () -> orderService.createOrder(productId, quantity));
        assertEquals("Notification failed", ex.getMessage());

        // verify payment was called
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        // notification was attempted
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));

        // transaction should have rolled back: no order persisted, stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(20, after.getStock());
    }
}
