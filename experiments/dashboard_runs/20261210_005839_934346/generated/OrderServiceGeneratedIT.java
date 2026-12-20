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
        orderRepository.deleteAll();
        productRepository.deleteAll();
    }

    private Product createProduct(BigDecimal price, int stock) {
        Product p = Product.builder()
                .name("TestProduct")
                .price(price)
                .stock(stock)
                .build();
        return productRepository.save(p);
    }

    @Test
    void testCreateOrderSuccess() {
        Product product = createProduct(BigDecimal.valueOf(10.00), 100);
        int quantity = 5;
        BigDecimal expectedTotal = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(expectedTotal)).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        Order order = orderService.createOrder(product.getId(), quantity);

        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(expectedTotal, order.getTotal());
        assertEquals(95, productRepository.findById(product.getId()).orElseThrow().getStock());
        verify(paymentClient, times(1)).pay(expectedTotal);
        ArgumentCaptor<Order> orderCaptor = ArgumentCaptor.forClass(Order.class);
        verify(notificationClient, times(1)).sendConfirmation(orderCaptor.capture());
        assertEquals(order.getId(), orderCaptor.getValue().getId());
    }

    @Test
    void testCreateOrderInsufficientStock() {
        Product product = createProduct(BigDecimal.valueOf(20.00), 3);
        int quantity = 5;
        // payment should never be called
        when(paymentClient.pay(any())).thenReturn(true);

        InsufficientStockException ex = assertThrows(InsufficientStockException.class, () ->
                orderService.createOrder(product.getId(), quantity)
        );
        assertTrue(ex.getMessage().contains("Insufficient stock"));
        verifyNoInteractions(paymentClient);
        assertEquals(3, productRepository.findById(product.getId()).orElseThrow().getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderPaymentRejected() {
        Product product = createProduct(BigDecimal.valueOf(15.00), 50);
        int quantity = 2;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(total)).thenReturn(false);

        PaymentFailedException ex = assertThrows(PaymentFailedException.class, () ->
                orderService.createOrder(product.getId(), quantity)
        );
        assertTrue(ex.getMessage().contains("Payment was rejected"));
        verify(paymentClient, times(1)).pay(total);
        verifyNoInteractions(notificationClient);
        assertEquals(50, productRepository.findById(product.getId()).orElseThrow().getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderInvalidQuantityZero() {
        Product product = createProduct(BigDecimal.valueOf(5.00), 10);
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class, () ->
                orderService.createOrder(product.getId(), 0)
        );
        assertTrue(ex.getMessage().contains("Quantity must be positive"));
        verifyNoInteractions(paymentClient, notificationClient);
        assertEquals(10, productRepository.findById(product.getId()).orElseThrow().getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderInvalidQuantityNegative() {
        Product product = createProduct(BigDecimal.valueOf(5.00), 10);
        IllegalArgumentException ex = assertThrows(IllegalArgumentException.class, () ->
                orderService.createOrder(product.getId(), -3)
        );
        assertTrue(ex.getMessage().contains("Quantity must be positive"));
        verifyNoInteractions(paymentClient, notificationClient);
        assertEquals(10, productRepository.findById(product.getId()).orElseThrow().getStock());
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderProductNotFound() {
        Long nonExistingId = 9999L;
        when(paymentClient.pay(any())).thenReturn(true);
        ResourceNotFoundException ex = assertThrows(ResourceNotFoundException.class, () ->
                orderService.createOrder(nonExistingId, 1)
        );
        assertTrue(ex.getMessage().contains("Product not found"));
        verifyNoInteractions(paymentClient, notificationClient);
        assertTrue(orderRepository.findAll().isEmpty());
    }

    @Test
    void testCreateOrderExactStock() {
        Product product = createProduct(BigDecimal.valueOf(12.50), 7);
        int quantity = 7;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(total)).thenReturn(true);
        doNothing().when(notificationClient).sendConfirmation(any(Order.class));

        Order order = orderService.createOrder(product.getId(), quantity);
        assertNotNull(order.getId());
        assertEquals(OrderStatus.CONFIRMED, order.getStatus());
        assertEquals(0, productRepository.findById(product.getId()).orElseThrow().getStock());
        verify(paymentClient, times(1)).pay(total);
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));
    }

    @Test
    void testCreateOrderNotificationFailureTriggersRollback() {
        Product product = createProduct(BigDecimal.valueOf(30.00), 20);
        int quantity = 4;
        BigDecimal total = product.getPrice().multiply(BigDecimal.valueOf(quantity));
        when(paymentClient.pay(total)).thenReturn(true);
        doThrow(new RuntimeException("Notification failure"))
                .when(notificationClient).sendConfirmation(any(Order.class));

        RuntimeException ex = assertThrows(RuntimeException.class, () ->
                orderService.createOrder(product.getId(), quantity)
        );
        assertTrue(ex.getMessage().contains("Notification failure"));
        // transaction should roll back
        assertTrue(orderRepository.findAll().isEmpty());
        assertEquals(20, productRepository.findById(product.getId()).orElseThrow().getStock());
        verify(paymentClient, times(1)).pay(total);
        verify(notificationClient, times(1)).sendConfirmation(any(Order.class));
    }
}
