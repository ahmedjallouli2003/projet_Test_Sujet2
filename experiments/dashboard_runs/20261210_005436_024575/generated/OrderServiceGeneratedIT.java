package tn.enis.smartorder.generated;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.Mockito;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;
import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.entity.OrderStatus;
import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.exception.InsufficientStockException;
import tn.enis.smartorder.exception.PaymentFailedException;
import tn.enis.smartorder.exception.ResourceNotFoundException;
import tn.enis.smartorder.client.PaymentClient;
import tn.enis.smartorder.client.NotificationClient;
import tn.enis.smartorder.repository.OrderRepository;
import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.service.OrderService;
import tn.enis.smartorder.support.IntegrationTestBase;

import java.math.BigDecimal;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class OrderServiceGeneratedIT extends IntegrationTestBase {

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
        Product product = createProduct("Widget", BigDecimal.valueOf(20), 5);
        when(paymentClient.pay(BigDecimal.valueOf(40))).thenReturn(true);
        Order order = orderService.createOrder(product.getId(), 2);
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(BigDecimal.valueOf(40), order.getTotal());
        Product updated = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(3, updated.getStock());
        verify(paymentClient, times(1)).pay(BigDecimal.valueOf(40));
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void testCreateOrderInsufficientStock() {
        Product product = createProduct("Gadget", BigDecimal.valueOf(15), 3);
        // quantity 5 > stock 3
        assertThrows(InsufficientStockException.class, () -> orderService.createOrder(product.getId(), 5));
        // ensure no payment or notification
        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
        // stock unchanged
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(3, after.getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderPaymentRejected() {
        Product product = createProduct("Thing", BigDecimal.valueOf(30), 4);
        when(paymentClient.pay(BigDecimal.valueOf(60))).thenReturn(false);
        assertThrows(PaymentFailedException.class, () -> orderService.createOrder(product.getId(), 2));
        verify(paymentClient, times(1)).pay(BigDecimal.valueOf(60));
        verifyNoInteractions(notificationClient);
        // stock unchanged
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(4, after.getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderInvalidQuantityZero() {
        Product product = createProduct("Zero", BigDecimal.valueOf(10), 10);
        assertThrows(IllegalArgumentException.class, () -> orderService.createOrder(product.getId(), 0));
        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
        assertEquals(10, productRepository.findById(product.getId()).orElseThrow().getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderProductNotFound() {
        Long missingId = 999L;
        assertThrows(ResourceNotFoundException.class, () -> orderService.createOrder(missingId, 1));
        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderExactStock() {
        Product product = createProduct("Exact", BigDecimal.valueOf(12.5), 3);
        when(paymentClient.pay(BigDecimal.valueOf(37.5))).thenReturn(true);
        Order order = orderService.createOrder(product.getId(), 3);
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(0, after.getStock());
        verify(notificationClient, times(1)).sendConfirmation(order);
    }

    @Test
    void testCreateOrderTransactionRollbackOnNotificationFailure() {
        Product product = createProduct("Rollback", BigDecimal.valueOf(5), 5);
        when(paymentClient.pay(BigDecimal.valueOf(10))).thenReturn(true);
        doThrow(new RuntimeException("Notification failure")).when(notificationClient).sendConfirmation(any(Order.class));
        RuntimeException ex = assertThrows(RuntimeException.class, () -> orderService.createOrder(product.getId(), 2));
        assertEquals("Notification failure", ex.getMessage());
        // transaction rolled back: no order persisted, stock unchanged
        assertTrue(orderRepository.findAll().isEmpty());
        Product after = productRepository.findById(product.getId()).orElseThrow();
        assertEquals(5, after.getStock());
    }

    @Test
    void testCreateOrderNoPaymentWhenProductMissing() {
        Long missingId = 12345L;
        assertThrows(ResourceNotFoundException.class, () -> orderService.createOrder(missingId, 1));
        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }
}
