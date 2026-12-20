package tn.enis.smartorder.service;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.exception.InsufficientStockException;

@Service
@RequiredArgsConstructor
public class StockService {

    private final ProductRepository productRepository;

    public void checkStock(
            Product product,
            int quantity) {

        if (quantity <= 0) {

            throw new IllegalArgumentException(
                    "Quantity must be positive"
            );
        }

        if (product.getStock() < quantity) {

            throw new InsufficientStockException(
                    "Insufficient stock. Available: "
                            + product.getStock()
                            + ", requested: "
                            + quantity
            );
        }
    }

    public void decreaseStock(
            Product product,
            int quantity) {

        checkStock(product, quantity);

        product.setStock(
                product.getStock() - quantity
        );

        productRepository.save(product);
    }
}