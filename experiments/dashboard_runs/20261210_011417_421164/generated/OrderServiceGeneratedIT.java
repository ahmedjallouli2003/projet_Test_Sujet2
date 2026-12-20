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

    @MockitoBean
    private PaymentClient paymentClient;

    @MockitoBean
    private NotificationClient notificationClient;

    @BeforeEach
    void cleanDatabase() {
        // delete orders first, then products as required
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    // Helper matcher for BigDecimal amounts (scale‑insensitive)
    private BigDecimal amountEquals(BigDecimal expected) {
        return argThat(actual ->
                actual != null && actual.compareTo(expected) == 0);
    }

    @Test
    void successfulOrderCreation() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("Widget")
                .price(new BigDecimal("10.00"))
                .stock(100)
                .build());
        int quantity = 5;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        // act
        Order order = orderService.createOrder(product.getId(), quantity);

        // assert persistence
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(quantity, order.getQuantity());
        assertEquals(0, expectedTotal.compareTo(order.getTotal()));
        Optional<Order> persisted = orderRepository.findById(order.getId());
        assertTrue(persisted.isPresent());

        // assert stock change
        Product updatedProduct = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(95, updatedProduct.getStock());

        // verify external interactions
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void insufficientStock() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("Gadget")
                .price(new BigDecimal("20.00"))
                .stock(3)
                .build());
        int quantity = 5;

        // act & assert
        assertThrows(InsufficientStockException.class, () ->
                orderService.createOrder(product.getId(), quantity));

        // verify no external calls
        verifyNoInteractions(paymentClient, notificationClient);

        // verify no order persisted and stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(3, after.getStock());
    }

    @Test
    void rejectedPayment() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("Thing")
                .price(new BigDecimal("15.00"))
                .stock(50)
                .build());
        int quantity = 2;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(total))).thenReturn(false);

        // act & assert
        assertThrows(PaymentFailedException.class, () ->
                orderService.createOrder(product.getId(), quantity));

        // verify payment called, notification not called
        verify(paymentClient, times(1)).pay(amountEquals(total));
        verifyNoInteractions(notificationClient);

        // verify no order persisted and stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(50, after.getStock());
    }

    @Test
    void zeroQuantityRejected() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("ZeroItem")
                .price(new BigDecimal("5.00"))
                .stock(10)
                .build());

        // act & assert
        assertThrows(IllegalArgumentException.class, () ->
                orderService.createOrder(product.getId(), 0));

        verifyNoInteractions(paymentClient, notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(10, after.getStock());
    }

    @Test
    void negativeQuantityRejected() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("NegItem")
                .price(new BigDecimal("7.00"))
                .stock(10)
                .build());

        // act & assert
        assertThrows(IllegalArgumentException.class, () ->
                orderService.createOrder(product.getId(), -3));

        verifyNoInteractions(paymentClient, notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(10, after.getStock());
    }

    @Test
    void missingProductRejected() {
        // arrange
        Long nonExistingId = 999L;
        int quantity = 1;

        // act & assert
        assertThrows(ResourceNotFoundException.class, () ->
                orderService.createOrder(nonExistingId, quantity));

        verifyNoInteractions(paymentClient, notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void exactStockBoundary() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("ExactStock")
                .price(new BigDecimal("12.34"))
                .stock(4)
                .build());
        int quantity = 4;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(total))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        // act
        Order order = orderService.createOrder(product.getId(), quantity);

        // assert order persisted
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(quantity, order.getQuantity());
        assertEquals(0, total.compareTo(order.getTotal()));

        // assert stock reduced to zero
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(0, after.getStock());

        // verify interactions
        verify(paymentClient, times(1)).pay(amountEquals(total));
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void notificationFailureTriggersRollback() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("RollbackItem")
                .price(new BigDecimal("9.99"))
                .stock(20)
                .build());
        int quantity = 3;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(total))).thenReturn(true);
        doThrow(new RuntimeException("Notification error"))
                .when(notificationClient).sendConfirmation(any(Order.class));

        // act & assert
        RuntimeException ex = assertThrows(RuntimeException.class, () ->
                orderService.createOrder(product.getId(), quantity));
        assertEquals("Notification error", ex.getMessage());

        // verify payment was attempted
        verify(paymentClient, times(1)).pay(amountEquals(total));
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));

        // transaction should have rolled back: no order persisted, stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(20, after.getStock());
    }
}
