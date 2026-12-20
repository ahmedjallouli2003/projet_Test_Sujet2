package tn.enis.smartorder.generated;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentMatcher;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;
import org.springframework.test.context.ContextConfiguration;
import org.springframework.test.context.TestPropertySource;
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

@SpringJUnitConfig
@ContextConfiguration(classes = {OrderService.class, IntegrationTestBase.class})
@TestPropertySource(properties = {"spring.main.allow-bean-definition-overriding=true"})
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
        // Orders must be cleared before products as required
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    // Helper matcher for BigDecimal amount equality using compareTo
    private BigDecimal amountEquals(BigDecimal expected) {
        return argThat(actual -> actual != null && actual.compareTo(expected) == 0);
    }

    @Test
    @DisplayName("1. Successful order creation")
    void testSuccessfulOrderCreation() {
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
        Order savedOrder = orderService.createOrder(product.getId(), quantity);

        // assert persistence
        assertNotNull(savedOrder.getId());
        assertEquals(OrderStatus.CONFIRMED, savedOrder.getStatus());
        assertEquals(quantity, savedOrder.getQuantity());
        assertEquals(0, expectedTotal.compareTo(savedOrder.getTotal()));

        // assert stock change
        Product updatedProduct = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(95, updatedProduct.getStock());

        // verify external interactions
        verify(paymentClient, times(1)).pay(amountEquals(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(savedOrder);
    }

    @Test
    @DisplayName("2. Insufficient stock")
    void testInsufficientStock() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("Gadget")
                .price(new BigDecimal("15.00"))
                .stock(3)
                .build());
        int quantity = 5;

        // act & assert
        InsufficientStockException ex = assertThrows(InsufficientStockException.class,
                () -> orderService.createOrder(product.getId(), quantity));
        assertTrue(ex.getMessage().contains("Insufficient stock"));

        // verify no external calls
        verifyNoInteractions(paymentClient, notificationClient);

        // verify no order persisted and stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product unchanged = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(3, unchanged.getStock());
    }

    @Test
    @DisplayName("3. Rejected payment")
    void testRejectedPayment() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("Thingamajig")
                .price(new BigDecimal("20.00"))
                .stock(50)
                .build());
        int quantity = 2;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(total))).thenReturn(false);

        // act & assert
        PaymentFailedException ex = assertThrows(PaymentFailedException.class,
                () -> orderService.createOrder(product.getId(), quantity));
        assertTrue(ex.getMessage().contains("Payment was rejected"));

        // verify payment called, no notification
        verify(paymentClient, times(1)).pay(amountEquals(total));
        verifyNoInteractions(notificationClient);

        // verify no order persisted and stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product unchanged = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(50, unchanged.getStock());
    }

    @Test
    @DisplayName("4. Zero quantity")
    void testZeroQuantity() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("ZeroItem")
                .price(new BigDecimal("5.00"))
                .stock(10)
                .build());

        // act & assert
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> orderService.createOrder(product.getId(), 0));
        assertTrue(ex.getMessage().contains("Quantity must be positive"));

        verifyNoInteractions(paymentClient, notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
        Product unchanged = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(10, unchanged.getStock());
    }

    @Test
    @DisplayName("5. Negative quantity")
    void testNegativeQuantity() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("NegItem")
                .price(new BigDecimal("7.00"))
                .stock(20)
                .build());

        // act & assert
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class,
                () -> orderService.createOrder(product.getId(), -3));
        assertTrue(ex.getMessage().contains("Quantity must be positive"));

        verifyNoInteractions(paymentClient, notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
        Product unchanged = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(20, unchanged.getStock());
    }

    @Test
    @DisplayName("6. Missing product")
    void testMissingProduct() {
        // arrange
        Long nonExistingId = 999L;

        // act & assert
        ResourceNotFoundException ex = assertThrows(ResourceNotFoundException.class,
                () -> orderService.createOrder(nonExistingId, 1));
        assertTrue(ex.getMessage().contains("Product not found"));

        verifyNoInteractions(paymentClient, notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    @DisplayName("7. Exact stock boundary")
    void testExactStockBoundary() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("ExactStock")
                .price(new BigDecimal("12.50"))
                .stock(10)
                .build());
        int quantity = 10;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(total))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        // act
        Order savedOrder = orderService.createOrder(product.getId(), quantity);

        // assert
        assertNotNull(savedOrder.getId());
        assertEquals(OrderStatus.CONFIRMED, savedOrder.getStatus());
        assertEquals(quantity, savedOrder.getQuantity());
        assertEquals(0, total.compareTo(savedOrder.getTotal()));
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(0, after.getStock());
        verify(paymentClient, times(1)).pay(amountEquals(total));
        verify(notificationClient, times(1)).sendConfirmation(savedOrder);
    }

    @Test
    @DisplayName("8. Notification failure and rollback")
    void testNotificationFailureRollback() {
        // arrange
        Product product = productRepository.save(Product.builder()
                .name("RollbackItem")
                .price(new BigDecimal("8.00"))
                .stock(20)
                .build());
        int quantity = 4;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(amountEquals(total))).thenReturn(true);
        doThrow(new RuntimeException("Notification failure"))
                .when(notificationClient).sendConfirmation(any(Order.class));

        // act & assert
        RuntimeException ex = assertThrows(RuntimeException.class,
                () -> orderService.createOrder(product.getId(), quantity));
        assertTrue(ex.getMessage().contains("Notification failure"));

        // verify payment was invoked
        verify(paymentClient, times(1)).pay(amountEquals(total));
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));

        // transaction should have rolled back: no order persisted, stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product unchanged = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(20, unchanged.getStock());
    }
}
