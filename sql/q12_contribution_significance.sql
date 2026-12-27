WITH ranked_assignments AS (
    SELECT
        customer_id,
        experiment_group,
        assigned_at,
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
),
refunds_by_order AS (
    SELECT
        base_order_id,
        SUM(refund_net_revenue) AS refund_net_revenue
    FROM refunds_clean
    GROUP BY base_order_id
),
user_contribution AS (
    SELECT
        a.experiment_group,
        a.customer_id,
        COALESCE(SUM(
            o.net_revenue
            - o.rider_cost
            - o.packaging_cost
            + COALESCE(r.refund_net_revenue, 0)
        ), 0) AS contribution
    FROM assignments a
    LEFT JOIN orders_clean o
        ON o.customer_id = a.customer_id
       AND o.status = 'delivered'
       AND o.day_type = 'Night'
       AND o.order_date >= '2026-09-28'
       AND o.order_date < '2026-11-23'
    LEFT JOIN refunds_by_order r
        ON r.base_order_id = o.order_id
    GROUP BY a.experiment_group, a.customer_id
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    ROUND(AVG(contribution), 4) AS avg_contribution_per_user,
    ROUND(STDDEV_SAMP(contribution), 4) AS sd_contribution_per_user,
    ROUND(MIN(contribution), 2) AS min_contribution,
    ROUND(MAX(contribution), 2) AS max_contribution
FROM user_contribution
GROUP BY experiment_group
ORDER BY experiment_group;
