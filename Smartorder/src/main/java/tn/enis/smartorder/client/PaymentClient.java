package tn.enis.smartorder.client;

import java.math.BigDecimal;

public interface PaymentClient {

    boolean pay(BigDecimal amount);
}