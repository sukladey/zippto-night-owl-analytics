SELECT
    o.day_type,
    COUNT(*) AS refund_rows,
    COUNT(DISTINCT r.base_order_id) AS distinct_refunded_orders,
    ROUND(SUM(r.gmv), 2) AS sum_refund_row_gmv,
    ROUND(SUM(r.refund_net_revenue), 2) AS sum_refund_net_revenue,
    ROUND(AVG(r.gmv), 2) AS average_gmv_per_refund_row
FROM refunds_clean r
INNER JOIN orders_clean o
    ON r.base_order_id = o.order_id
WHERE o.status = 'delivered'
  AND o.order_date >= '2026-09-28'
  AND o.order_date < '2026-11-23'
GROUP BY o.day_type;
