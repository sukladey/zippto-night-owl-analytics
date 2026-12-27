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
user_conversions AS (
    SELECT
        a.experiment_group,
        a.customer_id,
        MAX(CASE WHEN o.order_id IS NOT NULL THEN 1 ELSE 0 END) AS converted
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
    SUM(converted) AS converted_users,
    ROUND(100.0 * AVG(converted), 4) AS conversion_rate_pct
FROM user_conversions
GROUP BY experiment_group
ORDER BY experiment_group;
