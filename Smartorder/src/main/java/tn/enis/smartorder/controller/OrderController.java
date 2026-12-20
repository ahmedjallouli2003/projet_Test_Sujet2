package tn.enis.smartorder.controller;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import tn.enis.smartorder.dto.CreateOrderRequest;
import tn.enis.smartorder.dto.OrderResponse;

import tn.enis.smartorder.entity.Order;
import tn.enis.smartorder.service.OrderService;

import java.util.List;

@RestController
@RequestMapping("/api/orders")
@RequiredArgsConstructor
public class OrderController {

    private final OrderService orderService;

    @PostMapping
    public ResponseEntity<OrderResponse> createOrder(
            @Valid @RequestBody CreateOrderRequest request) {

        Order order = orderService.createOrder(
                request.productId(),
                request.quantity()
        );

        return ResponseEntity
                .status(HttpStatus.CREATED)
                .body(OrderResponse.fromEntity(order));
    }

    @GetMapping
    public List<OrderResponse> findAll() {

        return orderService.findAll()
                .stream()
                .map(OrderResponse::fromEntity)
                .toList();
    }

    @GetMapping("/{id}")
    public OrderResponse findById(
            @PathVariable Long id) {

        return OrderResponse.fromEntity(
                orderService.findById(id)
        );
    }

    @GetMapping("/product/{productId}")
    public List<OrderResponse> findByProductId(
            @PathVariable Long productId) {

        return orderService.findByProductId(productId)
                .stream()
                .map(OrderResponse::fromEntity)
                .toList();
    }
}