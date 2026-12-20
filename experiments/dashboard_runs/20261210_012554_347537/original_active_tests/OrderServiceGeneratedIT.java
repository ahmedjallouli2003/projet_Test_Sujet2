
package tn.enis.smartorder.generated;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import java.math.BigDecimal;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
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

public class OrderServiceGeneratedIT extends IntegrationTestBase {

    @Autowired
    private OrderService orderService;

    @Autowired
    private ProductService productService;

    @Autowired
    private OrderRepository orderRepository;

    @Autowired
    private ProductRepository productRepository;

    @MockitoBean
    private PaymentClient paymentClient;

    @MockitoBean
    private NotificationClient notificationClient;

    @BeforeEach
    void cleanDatabase() {
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    private Product createProduct(
            String name, BigDecimal price, int stock) {

        CreateProductRequest request =
                new CreateProductRequest(name, price, stock);

        return productService.createProduct(request);
    }

    // Scale-independent Mockito argument matcher
    private BigDecimal amountEquals(BigDecimal expected) {
        return argThat(actual ->
                actual != null &&
                        actual.compareTo(expected) == 0
        );
    }

    // Scale-independent monetary assertion
    private void assertAmountEquals(
            BigDecimal expected, BigDecimal actual) {

        assertNotNull(actual);

        assertEquals(
                0,
                expected.compareTo(actual),
                "Expected amount: " + expected
                        + ", actual amount: " + actual
        );
    }

    @Test
    void testCreateOrderSuccess() {

        Product product = createProduct(
                "Widget", new BigDecimal("10.00"), 100);

        BigDecimal expectedTotal = new BigDecimal("50.00");

        when(paymentClient.pay(amountEquals(expectedTotal)))
                .thenReturn(true);

        Order order = orderService.createOrder(
                product.getId(), 5);

        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());

        assertAmountEquals(expectedTotal, order.getTotal());

        Product refreshed = productRepository
                .findById(product.getId())
                .orElseThrow();

        assertEquals(95, refreshed.getStock());

        Order persisted = orderRepository
                .findById(order.getId())
                .orElseThrow();

        assertEquals(1L, orderRepository.count());
        assertEquals(OrderStatus.CONFIRMED, persisted.getStatus());
        assertEquals(5, persisted.getQuantity());
        assertAmountEquals(expectedTotal, persisted.getTotal());

        verify(paymentClient, times(1))
                .pay(amountEquals(expectedTotal));

        verify(notificationClient, times(1))
                .sendConfirmation(eq(order));
    }

    @Test
    void testCreateOrderInsufficientStock() {

        Product product = createProduct(
                "Gadget", new BigDecimal("15.00"), 3);

        assertThrows(
                InsufficientStockException.class,
                () -> orderService.createOrder(product.getId(), 5)
        );

        Product refreshed = productRepository
                .findById(product.getId())
                .orElseThrow();

        assertEquals(3, refreshed.getStock());
        assertEquals(0L, orderRepository.count());

        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void testCreateOrderPaymentRejected() {

        Product product = createProduct(
                "Thing", new BigDecimal("10.00"), 10);

        BigDecimal total = new BigDecimal("30.00");

        when(paymentClient.pay(amountEquals(total)))
                .thenReturn(false);

        assertThrows(
                PaymentFailedException.class,
                () -> orderService.createOrder(product.getId(), 3)
        );

        assertEquals(0L, orderRepository.count());

        Product refreshed = productRepository
                .findById(product.getId())
                .orElseThrow();

        assertEquals(10, refreshed.getStock());

        verify(paymentClient, times(1))
                .pay(amountEquals(total));

        verifyNoInteractions(notificationClient);
    }

    @Test
    void testCreateOrderInvalidQuantityZero() {

        Product product = createProduct(
                "ZeroQty", new BigDecimal("5.00"), 20);

        assertThrows(
                IllegalArgumentException.class,
                () -> orderService.createOrder(product.getId(), 0)
        );

        Product refreshed = productRepository
                .findById(product.getId())
                .orElseThrow();

        assertEquals(20, refreshed.getStock());
        assertEquals(0L, orderRepository.count());

        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void testCreateOrderInvalidQuantityNegative() {

        Product product = createProduct(
                "NegQty", new BigDecimal("5.00"), 20);

        assertThrows(
                IllegalArgumentException.class,
                () -> orderService.createOrder(product.getId(), -2)
        );

        Product refreshed = productRepository
                .findById(product.getId())
                .orElseThrow();

        assertEquals(20, refreshed.getStock());
        assertEquals(0L, orderRepository.count());

        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void testCreateOrderProductNotFound() {

        Long missingId = Long.MAX_VALUE;

        assertFalse(productRepository.existsById(missingId));

        assertThrows(
                ResourceNotFoundException.class,
                () -> orderService.createOrder(missingId, 1)
        );

        assertEquals(0L, orderRepository.count());

        verifyNoInteractions(paymentClient, notificationClient);
    }

    @Test
    void testCreateOrderExactStock() {

        Product product = createProduct(
                "Exact", new BigDecimal("5.00"), 5);

        BigDecimal total = new BigDecimal("25.00");

        when(paymentClient.pay(amountEquals(total)))
                .thenReturn(true);

        Order order = orderService.createOrder(
                product.getId(), 5);

        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());

        assertAmountEquals(total, order.getTotal());

        Product refreshed = productRepository
                .findById(product.getId())
                .orElseThrow();

        assertEquals(0, refreshed.getStock());

        assertTrue(orderRepository.existsById(order.getId()));
        assertEquals(1L, orderRepository.count());

        verify(paymentClient, times(1))
                .pay(amountEquals(total));

        verify(notificationClient, times(1))
                .sendConfirmation(eq(order));
    }

    @Test
    void testCreateOrderNotificationFailureRollback() {

        Product product = createProduct(
                "Rollback", new BigDecimal("10.00"), 10);

        BigDecimal total = new BigDecimal("20.00");

        when(paymentClient.pay(amountEquals(total)))
                .thenReturn(true);

        doThrow(new RuntimeException("notification error"))
                .when(notificationClient)
                .sendConfirmation(any(Order.class));

        RuntimeException ex = assertThrows(
                RuntimeException.class,
                () -> orderService.createOrder(product.getId(), 2)
        );

        assertEquals("notification error", ex.getMessage());

        assertEquals(0L, orderRepository.count());

        Product refreshed = productRepository
                .findById(product.getId())
                .orElseThrow();

        assertEquals(10, refreshed.getStock());

        verify(paymentClient, times(1))
                .pay(amountEquals(total));

        verify(notificationClient, times(1))
                .sendConfirmation(any(Order.class));
    }
}
