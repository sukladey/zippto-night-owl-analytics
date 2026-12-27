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
city_counts AS (
    SELECT
        a.experiment_group,
        c.city,
        COUNT(*) AS assigned_users
    FROM assignments a
    INNER JOIN customers c
        ON a.customer_id = c.customer_id
    GROUP BY a.experiment_group, c.city
)
SELECT
    experiment_group,
    city,
    assigned_users,
    ROUND(
        100.0 * assigned_users /
        SUM(assigned_users) OVER (PARTITION BY experiment_group),
        2
    ) AS group_share_pct
FROM city_counts
ORDER BY city, experiment_group;
