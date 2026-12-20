package tn.enis.smartorder.generated;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.test.context.junit.jupiter.SpringExtension;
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

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.*;

@ExtendWith(SpringExtension.class)
class OrderServiceGeneratedIT extends IntegrationTestBase {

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
        // orders must be cleared before products as required
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    // Helper for strict BigDecimal matching
    private BigDecimal amountEquals(BigDecimal expected) {
        return argThat(actual ->
                actual != null && actual.compareTo(expected) == 0);
    }

    @Test
    void successfulOrderCreation() {
        // given
        Product product = productRepository.save(Product.builder()
                .name("Widget")
                .price(new BigDecimal("19.99"))
                .stock(10)
                .build());
        int quantity = 3;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        // when
        Order savedOrder = orderService.createOrder(product.getId(), quantity);

        // then
        assertNotNull(savedOrder.getId());
        assertEquals(OrderStatus.CONFIRMED, savedOrder.getStatus());
        assertEquals(quantity, savedOrder.getQuantity());
        assertEquals(0, expectedTotal.compareTo(savedOrder.getTotal()));
        // stock decreased
        Product updatedProduct = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(7, updatedProduct.getStock());
        // verify external interactions
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(savedOrder);
    }

    @Test
    void insufficientStock() {
        // given
        Product product = productRepository.save(Product.builder()
                .name("Gadget")
                .price(new BigDecimal("5.00"))
                .stock(2)
                .build());
        int quantity = 5;
        final Long productId = product.getId();
        // when / then
        InsufficientStockException ex = assertThrows(InsufficientStockException.class,
                () -> orderService.createOrder(productId, quantity));
        assertThat(ex.getMessage()).contains("Insufficient stock");
        // no order persisted
        assertTrue(orderRepository.findAll().isEmpty());
        // stock unchanged
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(2, after.getStock());
        // external services not called
        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void rejectedPayment() {
        // given
        Product product = productRepository.save(Product.builder()
                .name("Thing")
                .price(new BigDecimal("10.00"))
                .stock(5)
                .build());
        int quantity = 2;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(false);
        final Long productId = product.getId();
        // when / then
        PaymentFailedException ex = assertThrows(PaymentFailedException.class,
                () -> orderService.createOrder(productId, quantity));
        assertThat(ex.getMessage()).contains("Payment was rejected");
        // no order persisted
        assertTrue(orderRepository.findAll().isEmpty());
        // stock unchanged
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(5, after.getStock());
        // verify payment called, notification not called
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verifyNoInteractions(notificationClient);
    }

    @Test
    void zeroQuantity() {
        // given
        Product product = productRepository.save(Product.builder()
                .name("ZeroItem")
                .price(new BigDecimal("1.00"))
                .stock(10)
                .build());
        final Long productId = product.getId();
        // when / then
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> orderService.createOrder(productId, 0));
        assertThat(ex.getMessage()).contains("Quantity must be positive");
        // no external calls
        verifyNoInteractions(paymentClient, notificationClient);
        // stock unchanged
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(10, after.getStock());
    }

    @Test
    void negativeQuantity() {
        // given
        Product product = productRepository.save(Product.builder()
                .name("NegItem")
                .price(new BigDecimal("2.00"))
                .stock(10)
                .build());
        final Long productId = product.getId();
        // when / then
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> orderService.createOrder(productId, -3));
        assertThat(ex.getMessage()).contains("Quantity must be positive");
        verifyNoInteractions(paymentClient, notificationClient);
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(10, after.getStock());
    }

    @Test
    void missingProduct() {
        // given
        final Long missingId = 9999L;
        // when / then
        ResourceNotFoundException ex = assertThrows(ResourceNotFoundException.class,
                () -> orderService.createOrder(missingId, 1));
        assertThat(ex.getMessage()).contains("Product not found");
        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void exactStockBoundary() {
        // given
        Product product = productRepository.save(Product.builder()
                .name("Exact")
                .price(new BigDecimal("3.33"))
                .stock(4)
                .build());
        int quantity = 4;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));
        // when
        Order order = orderService.createOrder(product.getId(), quantity);
        // then
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(0, after.getStock());
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void notificationFailureTriggersRollback() {
        // given
        Product product = productRepository.save(Product.builder()
                .name("FailNotify")
                .price(new BigDecimal("7.50"))
                .stock(3)
                .build());
        int quantity = 2;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(expectedTotal))).thenReturn(true);
        doThrow(new RuntimeException("Notification error"))
                .when(notificationClient).sendConfirmation(any(Order.class));
        final Long productId = product.getId();
        // when / then
        RuntimeException ex = assertThrows(RuntimeException.class,
                () -> orderService.createOrder(productId, quantity));
        assertThat(ex.getMessage()).contains("Notification error");
        // order must not be persisted
        assertTrue(orderRepository.findAll().isEmpty());
        // stock must remain unchanged because transaction rolled back
        Product after = productRepository.findById(productId).orElseThrow();
        assertEquals(3, after.getStock());
        // payment was invoked before the failure
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));
    }
}
