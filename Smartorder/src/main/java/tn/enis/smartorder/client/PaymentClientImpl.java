package tn.enis.smartorder.client;

import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;

@Component
@Slf4j
public class PaymentClientImpl implements PaymentClient {

    @Override
    public boolean pay(BigDecimal amount) {

        log.info("Processing payment: {} TND", amount);

        if (amount == null || amount.signum() <= 0) {

            log.warn("Payment rejected: invalid amount");

            return false;
        }

        log.info("Payment accepted");

        return true;
    }
}