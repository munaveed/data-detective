-- One row per day: orders placed, payment rows, and money from delivered orders.
SELECT o.order_purchase_timestamp::date                    AS day,
       count(DISTINCT o.order_id)                          AS orders,
       count(p.order_id)                                   AS payments,
       coalesce(sum(p.payment_value)
                FILTER (WHERE o.order_status = 'delivered'), 0) AS sales
FROM store.orders o
LEFT JOIN store.payments p ON p.order_id = o.order_id
WHERE o.order_purchase_timestamp >= %(start)s
  AND o.order_purchase_timestamp <  %(end)s
GROUP BY 1
ORDER BY 1
