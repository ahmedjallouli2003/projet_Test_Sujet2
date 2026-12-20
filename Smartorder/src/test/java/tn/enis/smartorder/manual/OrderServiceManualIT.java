
package tn.enis.smartorder.manual;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

import tn.enis.smartorder.support.IntegrationTestBase;

import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.entity.OrderStatus;

import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.repository.OrderRepository;

import tn.enis.smartorder.service.OrderService;

import tn.enis.smartorder.client.PaymentClient;
import tn.enis.smartorder.client.NotificationClient;

import tn.enis.smartorder.exception.InsufficientStockException;
import tn.enis.smartorder.exception.PaymentFailedException;
import tn.enis.smartorder.exception.ResourceNotFoundException;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class OrderServiceManualIT extends IntegrationTestBase {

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

    private Product product;

    @BeforeEach
    void setUp() {

        orderRepository.deleteAll();
        productRepository.deleteAll();

        product = Product.builder()
                .name("Laptop")
                .price(new BigDecimal("1500.00"))
                .stock(10)
                .build();

        product = productRepository.saveAndFlush(product);
    }

    private int getCurrentStock() {

        return productRepository
                .findById(product.getId())
                .orElseThrow()
                .getStock();
    }

    // TEST 1 : Successful order

    @Test
    void shouldCreateOrderSuccessfully() {

        when(paymentClient.pay(
                new BigDecimal("3000.00")
        )).thenReturn(true);

        Order order = orderService.createOrder(
                product.getId(), 2
        );

        assertNotNull(order.getId());

        assertEquals(
                OrderStatus.CONFIRMED,
                order.getStatus()
        );

        assertEquals(
                0,
                new BigDecimal("3000.00")
                        .compareTo(order.getTotal())
        );

        assertEquals(1L, orderRepository.count());

        assertTrue(
                orderRepository.existsById(order.getId())
        );

        assertEquals(8, getCurrentStock());

        verify(paymentClient, times(1))
                .pay(new BigDecimal("3000.00"));

        verify(notificationClient, times(1))
                .sendConfirmation(argThat(saved ->
                        order.getId().equals(saved.getId())
                                && saved.getStatus()
                                == OrderStatus.CONFIRMED
                ));
    }

    // TEST 2 : Insufficient stock

    @Test
    void shouldRejectInsufficientStock() {

        assertThrows(
                InsufficientStockException.class,
                () -> orderService.createOrder(
                        product.getId(), 20
                )
        );

        assertEquals(10, getCurrentStock());

        assertEquals(0L, orderRepository.count());

        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }

    // TEST 3 : Payment rejected

    @Test
    void shouldRejectOrderWhenPaymentFails() {

        when(paymentClient.pay(
                new BigDecimal("3000.00")
        )).thenReturn(false);

        assertThrows(
                PaymentFailedException.class,
                () -> orderService.createOrder(
                        product.getId(), 2
                )
        );

        assertEquals(10, getCurrentStock());

        assertEquals(0L, orderRepository.count());

        verify(paymentClient, times(1))
                .pay(new BigDecimal("3000.00"));

        verifyNoInteractions(notificationClient);
    }

    // TEST 4 : Invalid quantity

    @Test
    void shouldRejectInvalidQuantity() {

        assertThrows(
                IllegalArgumentException.class,
                () -> orderService.createOrder(
                        product.getId(), -2
                )
        );

        assertEquals(10, getCurrentStock());

        assertEquals(0L, orderRepository.count());

        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }

    // TEST 5 : Product not found

    @Test
    void shouldRejectNonexistentProduct() {

        assertThrows(
                ResourceNotFoundException.class,
                () -> orderService.createOrder(
                        Long.MAX_VALUE, 2
                )
        );

        assertEquals(10, getCurrentStock());

        assertEquals(0L, orderRepository.count());

        verifyNoInteractions(paymentClient);
        verifyNoInteractions(notificationClient);
    }

    // TEST 6 : Exact stock quantity

    @Test
    void shouldAcceptOrderWithExactStock() {

        when(paymentClient.pay(
                new BigDecimal("15000.00")
        )).thenReturn(true);

        Order order = orderService.createOrder(
                product.getId(), 10
        );

        assertEquals(
                OrderStatus.CONFIRMED,
                order.getStatus()
        );

        assertEquals(0, getCurrentStock());

        assertEquals(1L, orderRepository.count());

        verify(paymentClient, times(1))
                .pay(new BigDecimal("15000.00"));

        verify(notificationClient, times(1))
                .sendConfirmation(any(Order.class));
    }

    // TEST 7 : Transaction rollback

    @Test
    void shouldRollbackWhenNotificationFails() {

        when(paymentClient.pay(
                new BigDecimal("3000.00")
        )).thenReturn(true);

        doThrow(new RuntimeException(
                "Notification service unavailable"
        )).when(notificationClient)
                .sendConfirmation(any(Order.class));

        assertThrows(
                RuntimeException.class,
                () -> orderService.createOrder(
                        product.getId(), 2
                )
        );

        assertEquals(10, getCurrentStock());

        assertEquals(0L, orderRepository.count());

        verify(paymentClient, times(1))
                .pay(new BigDecimal("3000.00"));
    }
}
