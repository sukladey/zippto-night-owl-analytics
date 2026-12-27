
-- ============================================================
-- ZIPPTO NIGHT OWL
-- MySQL 8 | Core business and data-quality analysis
--
-- Required tables:
-- orders_clean, refunds_clean, raw_orders, stores
--
-- Launch date: 2026-09-28
-- Analysis end date: 2026-11-22
-- Night window: 00:00-04:00 IST
-- ============================================================

-- Q1. Weekly delivered orders across the 16-week period
SELECT
    YEARWEEK(order_date, 3) AS year_week,
    MIN(order_date) AS week_start_date,
    COUNT(*) AS delivered_orders
FROM orders_clean
GROUP BY YEARWEEK(order_date, 3)
ORDER BY year_week;


-- Q2. Net GMV by city since launch, including refunds
WITH delivered AS (
    SELECT city, SUM(gmv) AS delivered_gmv
    FROM orders_clean
    WHERE order_date >= '2026-09-28'
    GROUP BY city
),
refunds AS (
    SELECT city, SUM(gmv) AS refund_gmv
    FROM refunds_clean
    WHERE order_date >= '2026-09-28'
    GROUP BY city
)
SELECT
    d.city,
    d.delivered_gmv,
    COALESCE(r.refund_gmv, 0) AS refund_gmv,
    d.delivered_gmv + COALESCE(r.refund_gmv, 0) AS net_gmv,
    RANK() OVER (
        ORDER BY d.delivered_gmv + COALESCE(r.refund_gmv, 0) DESC
    ) AS city_rank
FROM delivered d
LEFT JOIN refunds r ON d.city = r.city
ORDER BY city_rank;


-- Q3. Percentage of delivered orders that are night orders
SELECT
    COUNT(*) AS total_orders,
    SUM(day_type = 'Night') AS night_orders,
    ROUND(
        100.0 * SUM(day_type = 'Night') / COUNT(*), 2
    ) AS night_order_percentage
FROM orders_clean
WHERE order_date >= '2026-09-28';


-- Q4. GMV average order value: night vs day
SELECT
    day_type,
    COUNT(*) AS orders,
    SUM(gmv) AS total_gmv,
    ROUND(AVG(gmv), 2) AS gmv_aov
FROM orders_clean
WHERE order_date >= '2026-09-28'
GROUP BY day_type
ORDER BY day_type;


-- Q5. On-time delivery percentage: night vs day
SELECT
    day_type,
    COUNT(*) AS delivered_orders,
    SUM(is_on_time = 1) AS on_time_orders,
    ROUND(100.0 * AVG(is_on_time), 2) AS on_time_percentage
FROM orders_clean
WHERE order_date >= '2026-09-28'
GROUP BY day_type
ORDER BY day_type;


-- Q6. Contribution margin per order: night vs day
-- Night fixed store cost includes all 56 calendar nights,
-- including store-nights with zero orders.
WITH refund_impact AS (
    SELECT
        city,
        day_type,
        SUM(refund_net_revenue) AS refund_net_revenue
    FROM refunds_clean
    WHERE order_date >= '2026-09-28'
    GROUP BY city, day_type
),
city_variable AS (
    SELECT
        o.city,
        o.day_type,
        COUNT(*) AS order_count,
        SUM(o.net_revenue)
            + COALESCE(MAX(r.refund_net_revenue), 0)
            - SUM(o.rider_cost)
            - SUM(o.packaging_cost) AS variable_contribution
    FROM orders_clean o
    LEFT JOIN refund_impact r
        ON o.city = r.city
        AND o.day_type = r.day_type
    WHERE o.order_date >= '2026-09-28'
    GROUP BY o.city, o.day_type
),
city_fixed AS (
    SELECT
        city,
        COUNT(*) * 2300 * 56 AS fixed_night_cost
    FROM stores
    WHERE night_enabled = 1
    GROUP BY city
),
day_type_totals AS (
    SELECT
        v.day_type,
        SUM(v.order_count) AS order_count,
        SUM(v.variable_contribution) AS variable_contribution,
        SUM(
            CASE
                WHEN v.day_type = 'Night'
                THEN COALESCE(f.fixed_night_cost, 0)
                ELSE 0
            END
        ) AS fixed_store_cost
    FROM city_variable v
    LEFT JOIN city_fixed f ON v.city = f.city
    GROUP BY v.day_type
)
SELECT
    day_type,
    order_count,
    ROUND(variable_contribution, 2) AS variable_contribution,
    ROUND(fixed_store_cost, 2) AS fixed_store_cost,
    ROUND(variable_contribution - fixed_store_cost, 2)
        AS total_contribution,
    ROUND(
        (variable_contribution - fixed_store_cost) / order_count, 2
    ) AS contribution_per_order
FROM day_type_totals
ORDER BY day_type;


-- Q7. City with the most negative night contribution per order
WITH refund_impact AS (
    SELECT city, SUM(refund_net_revenue) AS refund_net_revenue
    FROM refunds_clean
    WHERE order_date >= '2026-09-28'
      AND day_type = 'Night'
    GROUP BY city
),
city_variable AS (
    SELECT
        o.city,
        COUNT(*) AS night_orders,
        SUM(o.net_revenue)
            + COALESCE(MAX(r.refund_net_revenue), 0)
            - SUM(o.rider_cost)
            - SUM(o.packaging_cost) AS variable_contribution
    FROM orders_clean o
    LEFT JOIN refund_impact r ON o.city = r.city
    WHERE o.order_date >= '2026-09-28'
      AND o.day_type = 'Night'
    GROUP BY o.city
),
city_fixed AS (
    SELECT
        city,
        COUNT(*) * 2300 * 56 AS fixed_night_cost
    FROM stores
    WHERE night_enabled = 1
    GROUP BY city
)
SELECT
    v.city,
    v.night_orders,
    ROUND(v.variable_contribution, 2) AS variable_contribution,
    ROUND(COALESCE(f.fixed_night_cost, 0), 2) AS fixed_cost,
    ROUND(
        (v.variable_contribution - COALESCE(f.fixed_night_cost, 0))
        / v.night_orders, 2
    ) AS contribution_per_night_order
FROM city_variable v
LEFT JOIN city_fixed f ON v.city = f.city
ORDER BY contribution_per_night_order ASC;


-- Q8. Night repeat customer rate since launch
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders_clean
    WHERE order_date >= '2026-09-28'
      AND day_type = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(night_orders >= 2) AS repeat_customers,
    ROUND(
        100.0 * SUM(night_orders >= 2) / COUNT(*), 2
    ) AS night_repeat_rate_percentage
FROM customer_orders;


-- Q9. Refunded GMV as a percentage of delivered GMV: night vs day
WITH delivered AS (
    SELECT
        day_type,
        SUM(gmv) AS delivered_gmv
    FROM orders_clean
    WHERE order_date >= '2026-09-28'
    GROUP BY day_type
),
refunds AS (
    SELECT
        day_type,
        SUM(gmv) AS refund_gmv
    FROM refunds_clean
    WHERE order_date >= '2026-09-28'
    GROUP BY day_type
)
SELECT
    d.day_type,
    d.delivered_gmv,
    COALESCE(r.refund_gmv, 0) AS refund_gmv,
    ROUND(
        100.0 * ABS(COALESCE(r.refund_gmv, 0)) / d.delivered_gmv, 2
    ) AS refund_rate_percentage
FROM delivered d
LEFT JOIN refunds r ON d.day_type = r.day_type
ORDER BY d.day_type;


-- Q10. Number of duplicate order rows in the raw dataset
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM raw_orders;


-- Q11. Number of raw timestamps explicitly stamped UTC (Z suffix)
SELECT
    COUNT(*) AS utc_stamped_rows
FROM raw_orders
WHERE TRIM(created_at) REGEXP 'Z$';


-- Q12. Experiment analysis
-- To be added after confirming the experiment_assignment.csv
-- column names and the required assignment table schema.


-- Q12. Free-delivery experiment: night orders per assigned user
-- Contribution excludes common fixed night-store costs.
-- Statistical significance and confidence intervals are evaluated
-- separately in the Python experiment analysis.

WITH assigned_users AS (
    SELECT
        customer_id,
        experiment_group
    FROM experiment_assignment
    WHERE assigned_at >= '2026-09-28'
),
night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders,
        SUM(gmv) AS night_gmv,
        SUM(net_revenue) AS night_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost
    FROM orders_clean
    WHERE order_date >= '2026-09-28'
      AND day_type = 'Night'
    GROUP BY customer_id
),
night_refunds AS (
    SELECT
        customer_id,
        SUM(refund_net_revenue) AS refund_revenue
    FROM refunds_clean
    WHERE order_date >= '2026-09-28'
      AND day_type = 'Night'
    GROUP BY customer_id
),
user_metrics AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COALESCE(o.night_orders, 0) AS night_orders,
        COALESCE(o.night_gmv, 0) AS night_gmv,
        COALESCE(o.night_revenue, 0)
            + COALESCE(r.refund_revenue, 0)
            - COALESCE(o.rider_cost, 0)
            - COALESCE(o.packaging_cost, 0)
            AS variable_contribution
    FROM assigned_users a
    LEFT JOIN night_orders o
        ON a.customer_id = o.customer_id
    LEFT JOIN night_refunds r
        ON a.customer_id = r.customer_id
)
SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(night_orders > 0) AS converting_users,
    SUM(night_orders) AS total_night_orders,
    ROUND(
        100.0 * SUM(night_orders > 0) / COUNT(*), 2
    ) AS conversion_percentage,
    ROUND(
        1.0 * SUM(night_orders) / COUNT(*), 4
    ) AS night_orders_per_assigned_user,
    ROUND(
        SUM(night_gmv) / COUNT(*), 2
    ) AS gmv_per_assigned_user,
    ROUND(
        SUM(variable_contribution) / COUNT(*), 2
    ) AS contribution_per_assigned_user,
    ROUND(
        SUM(night_gmv) / NULLIF(SUM(night_orders), 0), 2
    ) AS night_gmv_aov
FROM user_metrics
GROUP BY experiment_group
ORDER BY experiment_group;
