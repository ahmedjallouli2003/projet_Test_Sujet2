package tn.enis.smartorder.service;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import tn.enis.smartorder.dto.CreateProductRequest;
import tn.enis.smartorder.entity.Product;
import tn.enis.smartorder.repository.ProductRepository;
import tn.enis.smartorder.exception.ResourceNotFoundException;

import java.util.List;

@Service
@RequiredArgsConstructor
public class ProductService {

    private final ProductRepository productRepository;

    @Transactional
    public Product createProduct(
            CreateProductRequest request) {

        Product product = Product.builder()
                .name(request.name())
                .price(request.price())
                .stock(request.stock())
                .build();

        return productRepository.save(product);
    }

    public List<Product> findAll() {

        return productRepository.findAll();
    }

    public Product findById(Long id) {

        return productRepository.findById(id)
                .orElseThrow(() ->
                        new ResourceNotFoundException(
                                "Product not found: " + id
                        )
                );
    }

    @Transactional
    public Product updateProduct(
            Long id,
            CreateProductRequest request) {

        Product product = findById(id);

        product.setName(request.name());
        product.setPrice(request.price());
        product.setStock(request.stock());

        return productRepository.save(product);
    }
}