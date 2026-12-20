package tn.enis.smartorder.generated;

import jakarta.validation.ConstraintViolationException;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentMatcher;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.test.context.junit.jupiter.SpringExtension;
import tn.enis.smartorder.client.NotificationClient;
import tn.enis.smartorder.client.PaymentClient;
import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.entity.OrderStatus;
import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.exception.InsufficientStockException;
import tn.enis.smartorder.exception.PaymentFailedException;
import tn.enis.smartorder.exception.ResourceNotFoundException;
import tn.enis.smartorder.repository.OrderRepository;
import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.service.OrderService;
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
    private ProductRepository productRepository;

    @Autowired
    private OrderRepository orderRepository;

    @MockBean
    private PaymentClient paymentClient;

    @MockBean
    private NotificationClient notificationClient;

    @BeforeEach
    void cleanDatabase() {
        // Orders must be deleted before products as per rule
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    // Helper matcher for BigDecimal amount comparison (scale‑insensitive)
    private BigDecimal amountEquals(BigDecimal expected) {
        return argThat(actual ->
                actual != null && actual.compareTo(expected) == 0);
    }

    @Test
    void successfulOrderCreation() {
        // fixture
        Product product = Product.builder()
                .name("Widget")
                .price(new BigDecimal("12.34"))
                .stock(10)
                .build();
        product = productRepository.saveAndFlush(product);
        int quantity = 3;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));

        // mock payment success
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);
        // mock notification (void)
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        // act
        Order savedOrder = orderService.createOrder(product.getId(), quantity);

        // assert order persisted
        Optional<Order> opt = orderRepository.findById(savedOrder.getId());
        assertTrue(opt.isPresent(), "Order should be persisted");
        Order persisted = opt.get();
        assertEquals(OrderStatus.CONFIRMED, persisted.getStatus());
        assertEquals(quantity, persisted.getQuantity());
        assertEquals(0, expectedTotal.compareTo(persisted.getTotal()));

        // assert stock decreased
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(7, refreshed.getStock());

        // verify external interactions
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(persisted);
        verifyNoMoreInteractions(paymentClient, notificationClient);
    }

    @Test
    void insufficientStock() {
        Product product = Product.builder()
                .name("Gadget")
                .price(new BigDecimal("5.00"))
                .stock(2)
                .build();
        product = productRepository.saveAndFlush(product);
        int quantity = 5; // exceeds stock

        // act & assert
        InsufficientStockException ex = assertThrows(InsufficientStockException.class,
                () -> orderService.createOrder(product.getId(), quantity));
        assertTrue(ex.getMessage().contains("Insufficient stock"));

        // no order persisted
        assertTrue(orderRepository.findAll().isEmpty());
        // stock unchanged
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(2, refreshed.getStock());

        // external services not called
        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void rejectedPayment() {
        Product product = Product.builder()
                .name("Thingamajig")
                .price(new BigDecimal("20.00"))
                .stock(5)
                .build();
        product = productRepository.saveAndFlush(product);
        int quantity = 2;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));

        when(paymentClient.pay(amountEquals(total))).thenReturn(false);

        PaymentFailedException ex = assertThrows(PaymentFailedException.class,
                () -> orderService.createOrder(product.getId(), quantity));
        assertTrue(ex.getMessage().contains("Payment was rejected"));

        // no order persisted
        assertTrue(orderRepository.findAll().isEmpty());
        // stock unchanged
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(5, refreshed.getStock());

        verify(paymentClient, times(1)).pay(amountEquals(total));
        verifyNoInteractions(notificationClient);
    }

    @Test
    void zeroQuantity() {
        Product product = Product.builder()
                .name("ZeroItem")
                .price(new BigDecimal("1.00"))
                .stock(10)
                .build();
        product = productRepository.saveAndFlush(product);

        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> orderService.createOrder(product.getId(), 0));
        assertTrue(ex.getMessage().contains("Quantity must be positive"));

        assertTrue(orderRepository.findAll().isEmpty());
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(10, refreshed.getStock());
        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void negativeQuantity() {
        Product product = Product.builder()
                .name("NegItem")
                .price(new BigDecimal("2.00"))
                .stock(10)
                .build();
        product = productRepository.saveAndFlush(product);

        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> orderService.createOrder(product.getId(), -3));
        assertTrue(ex.getMessage().contains("Quantity must be positive"));

        assertTrue(orderRepository.findAll().isEmpty());
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(10, refreshed.getStock());
        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void missingProduct() {
        Long nonexistentId = 999L;
        ResourceNotFoundException ex = assertThrows(ResourceNotFoundException.class,
                () -> orderService.createOrder(nonexistentId, 1));
        assertTrue(ex.getMessage().contains("Product not found"));

        assertTrue(orderRepository.findAll().isEmpty());
        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void exactStockBoundary() {
        Product product = Product.builder()
                .name("ExactStock")
                .price(new BigDecimal("7.50"))
                .stock(4)
                .build();
        product = productRepository.saveAndFlush(product);
        int quantity = 4; // equals stock
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));

        when(paymentClient.pay(amountEquals(total))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        Order order = orderService.createOrder(product.getId(), quantity);

        // order persisted with zero stock left
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(0, refreshed.getStock());
        assertEquals(quantity, order.getQuantity());
        assertEquals(0, total.compareTo(order.getTotal()));
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());

        verify(paymentClient, times(1)).pay(amountEquals(total));
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void notificationFailureTriggersRollback() {
        Product product = Product.builder()
                .name("RollbackItem")
                .price(new BigDecimal("15.00"))
                .stock(6)
                .build();
        product = productRepository.saveAndFlush(product);
        int quantity = 2;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));

        when(paymentClient.pay(amountEquals(total))).thenReturn(true);
        doThrow(new RuntimeException("Notification service down"))
                .when(notificationClient).sendConfirmation(any(Order.class));

        RuntimeException ex = assertThrows(RuntimeException.class,
                () -> orderService.createOrder(product.getId(), quantity));
        assertTrue(ex.getMessage().contains("Notification service down"));

        // transaction should rollback: no order, stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(6, refreshed.getStock());

        verify(paymentClient, times(1)).pay(amountEquals(total));
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));
    }
}
