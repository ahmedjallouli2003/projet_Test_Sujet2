package tn.enis.smartorder.client;

import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import tn.enis.smartorder.entity.Order;

@Component
@Slf4j
public class NotificationClientImpl
        implements NotificationClient {

    @Override
    public void sendConfirmation(Order order) {

        log.info(
                "Confirmation sent for order {}. Total: {} TND",
                order.getId(),
                order.getTotal()
        );
    }
}