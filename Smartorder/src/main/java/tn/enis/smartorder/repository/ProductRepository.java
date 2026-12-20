package tn.enis.smartorder.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import tn.enis.smartorder.entity.Product;

@Repository
public interface ProductRepository
        extends JpaRepository<Product, Long> {
}