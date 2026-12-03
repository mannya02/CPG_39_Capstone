# Arduino sensor sketch

Sketch not available.

The ESP32 firmware in `../esp32_dashboard/` expects one CSV line per second over UART
(ESP32 GPIO16 / RX2, 9600 baud, 8N1) in this order:

    temperature,tds,turbidity_class,pH

where `turbidity_class` is an integer 1 to 5 (1 Excellent, 2 Good, 3 Moderate, 4 Poor, 5 Very Dirty).
