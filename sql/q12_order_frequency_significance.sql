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
user_orders AS (
    SELECT
        a.experiment_group,
        a.customer_id,
        COUNT(o.order_id) AS night_orders
    FROM assignments a
    LEFT JOIN orders_clean o
        ON o.customer_id = a.customer_id
       AND o.status = 'delivered'
       AND o.day_type = 'Night'
       AND o.order_date >= '2026-09-28'
       AND o.order_date < '2026-11-23'
    GROUP BY a.experiment_group, a.customer_id
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(AVG(night_orders), 6) AS avg_night_orders_per_user,
    ROUND(STDDEV_SAMP(night_orders), 6) AS sd_night_orders_per_user,
    ROUND(VAR_SAMP(night_orders), 6) AS variance_night_orders_per_user
FROM user_orders
GROUP BY experiment_group
ORDER BY experiment_group;
