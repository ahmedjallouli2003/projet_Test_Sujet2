package tn.enis.smartorder.dto;

import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.entity.OrderStatus;

import java.math.BigDecimal;
import java.time.LocalDateTime;

public record OrderResponse(

        Long id,
        Long productId,
        String productName,
        Integer quantity,
        BigDecimal total,
        OrderStatus status,
        LocalDateTime createdAt

) {

    public static OrderResponse fromEntity(Order order) {

        return new OrderResponse(
                order.getId(),
                order.getProduct().getId(),
                order.getProduct().getName(),
                order.getQuantity(),
                order.getTotal(),
                order.getStatus(),
                order.getCreatedAt()
        );
    }
}