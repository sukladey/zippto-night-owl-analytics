WITH ranked_assignments AS (
    SELECT
        customer_id,
        experiment_group,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY assigned_at
        ) AS rn
    FROM experiment_assignment
    WHERE assigned_at >= '2026-09-28'
      AND assigned_at < '2026-11-23'
),
assignments AS (
    SELECT customer_id, experiment_group
    FROM ranked_assignments
    WHERE rn = 1
)
SELECT
    a.experiment_group,
    COUNT(o.order_id) AS night_orders,
    ROUND(SUM(o.gmv), 2) AS gmv_inr,
    ROUND(SUM(o.discount), 2) AS discount_inr,
    ROUND(SUM(o.delivery_fee), 2) AS delivery_fee_inr,
    ROUND(AVG(o.delivery_fee), 2) AS avg_delivery_fee_per_order,
    ROUND(SUM(o.net_revenue), 2) AS net_revenue_inr,
    ROUND(
        SUM(o.net_revenue) / NULLIF(COUNT(o.order_id), 0),
        2
    ) AS net_revenue_per_order
FROM assignments a
LEFT JOIN orders_clean o
    ON a.customer_id = o.customer_id
   AND o.status = 'delivered'
   AND o.day_type = 'Night'
   AND o.order_date >= '2026-09-28'
   AND o.order_date < '2026-11-23'
GROUP BY a.experiment_group
ORDER BY a.experiment_group;
