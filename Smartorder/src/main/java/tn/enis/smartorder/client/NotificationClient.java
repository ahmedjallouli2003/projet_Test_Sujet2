package tn.enis.smartorder.client;

import tn.enis.smartorder.entity.Order;

public interface NotificationClient {

    void sendConfirmation(Order order);
}