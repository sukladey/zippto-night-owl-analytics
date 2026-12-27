WITH ranked_assignments AS (
    SELECT
        customer_id,
        experiment_group,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY assigned_at ASC
        ) AS rn
    FROM experiment_assignment
    WHERE assigned_at >= '2026-09-28'
      AND assigned_at < '2026-11-23'
),
assignments AS (
    SELECT customer_id, experiment_group
    FROM ranked_assignments
    WHERE rn = 1
),
refund_by_order AS (
    SELECT
        base_order_id,
        SUM(refund_net_revenue) AS refund_net_revenue
    FROM refunds_clean
    GROUP BY base_order_id
)
SELECT
    a.experiment_group,
    COUNT(DISTINCT a.customer_id) AS assigned_users,
    COUNT(o.order_id) AS night_orders,
    ROUND(SUM(o.net_revenue), 2) AS net_revenue_inr,
    ROUND(SUM(o.rider_cost), 2) AS rider_cost_inr,
    ROUND(SUM(o.packaging_cost), 2) AS packaging_cost_inr,
    ROUND(SUM(COALESCE(r.refund_net_revenue, 0)), 2) AS refund_net_revenue_inr,
    ROUND(
        SUM(
            o.net_revenue
            - o.rider_cost
            - o.packaging_cost
            + COALESCE(r.refund_net_revenue, 0)
        ),
        2
    ) AS variable_contribution_inr,
    ROUND(
        SUM(
            o.net_revenue
            - o.rider_cost
            - o.packaging_cost
            + COALESCE(r.refund_net_revenue, 0)
        ) / NULLIF(COUNT(DISTINCT a.customer_id), 0),
        2
    ) AS contribution_per_assigned_user_inr
FROM assignments a
LEFT JOIN orders_clean o
    ON a.customer_id = o.customer_id
   AND o.status = 'delivered'
   AND o.day_type = 'Night'
   AND o.order_date >= '2026-09-28'
   AND o.order_date < '2026-11-23'
LEFT JOIN refund_by_order r
    ON o.order_id = r.base_order_id
GROUP BY a.experiment_group
ORDER BY a.experiment_group;
