package tn.enis.smartorder.generated;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import java.math.BigDecimal;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;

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

    @MockBean
    private PaymentClient paymentClient;

    @MockBean
    private NotificationClient notificationClient;

    @BeforeEach
    void cleanDatabase() {
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    private Product createProduct(String name, BigDecimal price, int stock) {
        CreateProductRequest request = new CreateProductRequest(name, price, stock);
        return productService.createProduct(request);
    }

    @Test
    void testCreateOrderSuccess() {
        Product product = createProduct("Widget", new BigDecimal("10.00"), 100);
        BigDecimal expectedTotal = new BigDecimal("50.00");
        when(paymentClient.pay(eq(expectedTotal))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        Order order = orderService.createOrder(product.getId(), 5);

        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(expectedTotal, order.getTotal());
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(95, refreshed.getStock());
        verify(paymentClient, times(1)).pay(eq(expectedTotal));
        verify(notificationClient, times(1)).sendConfirmation(eq(order));
    }

    @Test
    void testCreateOrderInsufficientStock() {
        Product product = createProduct("Gadget", new BigDecimal("15.00"), 3);
        // paymentClient should never be called
        when(paymentClient.pay(any())).thenReturn(true);

        assertThrows(InsufficientStockException.class, () -> orderService.createOrder(product.getId(), 5));
        verify(paymentClient, never()).pay(any());
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(3, refreshed.getStock());
    }

    @Test
    void testCreateOrderPaymentRejected() {
        Product product = createProduct("Thing", new BigDecimal("10.00"), 10);
        BigDecimal total = new BigDecimal("30.00");
        when(paymentClient.pay(eq(total))).thenReturn(false);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        assertThrows(PaymentFailedException.class, () -> orderService.createOrder(product.getId(), 3));
        // ensure no order persisted
        List<Order> orders = orderRepository.findAll();
        assertTrue(orders.isEmpty());
        // stock unchanged
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(10, refreshed.getStock());
        verify(notificationClient, never()).sendConfirmation(any());
    }

    @Test
    void testCreateOrderInvalidQuantityZero() {
        Product product = createProduct("ZeroQty", new BigDecimal("5.00"), 20);
        assertThrows(IllegalArgumentException.class, () -> orderService.createOrder(product.getId(), 0));
        verifyNoInteractions(paymentClient, notificationClient);
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(20, refreshed.getStock());
    }

    @Test
    void testCreateOrderInvalidQuantityNegative() {
        Product product = createProduct("NegQty", new BigDecimal("5.00"), 20);
        assertThrows(IllegalArgumentException.class, () -> orderService.createOrder(product.getId(), -2));
        verifyNoInteractions(paymentClient, notificationClient);
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(20, refreshed.getStock());
    }

    @Test
    void testCreateOrderProductNotFound() {
        when(paymentClient.pay(any())).thenReturn(true);
        assertThrows(ResourceNotFoundException.class, () -> orderService.createOrder(999L, 1));
        verify(paymentClient, never()).pay(any());
        verifyNoInteractions(notificationClient);
    }

    @Test
    void testCreateOrderExactStock() {
        Product product = createProduct("Exact", new BigDecimal("5.00"), 5);
        BigDecimal total = new BigDecimal("25.00");
        when(paymentClient.pay(eq(total))).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        Order order = orderService.createOrder(product.getId(), 5);
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(0, refreshed.getStock());
        verify(paymentClient, times(1)).pay(eq(total));
        verify(notificationClient, times(1)).sendConfirmation(eq(order));
    }

    @Test
    void testCreateOrderNotificationFailureRollback() {
        Product product = createProduct("Rollback", new BigDecimal("10.00"), 10);
        BigDecimal total = new BigDecimal("20.00");
        when(paymentClient.pay(eq(total))).thenReturn(true);
        doThrow(new RuntimeException("notification error")).when(notificationClient).sendConfirmation(any(Order.class));

        RuntimeException ex = assertThrows(RuntimeException.class, () -> orderService.createOrder(product.getId(), 2));
        assertEquals("notification error", ex.getMessage());
        // transaction should roll back: no order persisted, stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product refreshed = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(10, refreshed.getStock());
    }
}
