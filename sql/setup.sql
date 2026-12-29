-- The store schema is the working copy that the app checks, breaks and fixes.
-- The original data stays untouched in the public schema.
CREATE SCHEMA IF NOT EXISTS store;

DROP TABLE IF EXISTS store.orders, store.payments;

CREATE TABLE store.orders (LIKE public.orders INCLUDING ALL);
-- No unique key here on purpose: a file loaded twice must be able to get in.
CREATE TABLE store.payments (LIKE public.payments INCLUDING ALL);

INSERT INTO store.orders SELECT * FROM public.orders;
INSERT INTO store.payments SELECT * FROM public.payments;

CREATE INDEX store_orders_day ON store.orders (order_purchase_timestamp);
CREATE INDEX store_payments_order ON store.payments (order_id);
