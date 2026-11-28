# Análisis WEBDEV-1420

*Generado: 2026-11-25 23:32*

El análisis completo del ticket **WEBDEV-1420** (*My Account- Orders- Shipped Data*) quedó guardado en [WEBDEV-1420.md](file:///home/coraje/legion_code/mercury/tickets_report/WEBDEV-1420.md).

### Resumen Ejecutivo

- **Estado actual**: Reabierto a **In Progress** el 2026-11-19 por Shannon McLean (*"This is still broken... Date Shipped 12/30/1899"*).
- **Por qué sigue fallando**: El ticket abarca **dos flujos distintos**, pero el trabajo previo (`WEBDEV-1545`, `WEBDEV-1546`, `DSO-262`) solo cubrió parte de **Online Orders**:
  1. **Showroom Orders (`Date Shipped: 12/30/1899`)** — Flujo `orders_history`:
     - [showroomOrders.js](file:///home/coraje/legion_code/mercury/frontend/components/customer/showroomOrders.js#L363-L377) lee `product.shipping_info.date_shipped`, `carrier` y `tracking_number` desde [get-history-room-products.handler.ts](file:///home/coraje/legion_code/mercury/nest-magento-connector/lib/handlers/orders-history/get-history-room-products.handler.ts#L97-L121) y [get_history_room_products.sql](file:///home/coraje/legion_code/mercury/nest-magento-connector/lib/sql/orders-history/get_history_room_products.sql) (`history_product.dateShipped`).
     - Como confirmaron Daniel Alvarez y Matias Denda en Slack, M3/Burro está enviando `1899-12-30` (fecha centinela/nula de M3) en la cola `magento.system.orders.history.infor.in.q`. El nuevo `consumer-shipping` **no toca `history_product`**, por lo que Showroom Orders nunca cambió.
  2. **Online Orders (sin shipments ni tracking)** — Flujo `shipping`:
     - [onlineOrders.js](file:///home/coraje/legion_code/mercury/frontend/components/customer/onlineOrders.js#L309-L326) lee `sales_shipment` y `sales_shipment_track` ([get_order_shipments.sql](file:///home/coraje/legion_code/mercury/nest-magento-connector/lib/sql/sales/get_order_shipments.sql)).
     - [magento-mercury-consumer-shipping](file:///home/coraje/legion_code/mercury/magento-mercury-consumer-shipping/src/flows/shipping_create.mycel) (`DSO-262`) solo está deployado en `dev` (pendiente `staging`/`prod`), y según su documentación los mensajes de `m3-services-b` → Burro suelen llegar con `tracks` vacíos, creando el shipment sin tracking.
- **Dificultad estimada**: **Alta** (involucra mapeo en M3/Burro para `orders_history` y `shipping`, guarda defensiva en `nest-magento-connector` / `frontend` contra `1899-12-30`, y promoción de `DSO-262` a `stg`/`prod`).
