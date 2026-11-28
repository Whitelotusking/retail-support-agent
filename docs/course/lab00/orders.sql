CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    delivery_status TEXT NOT NULL
);

INSERT INTO orders (id, customer_id, delivery_status)
VALUES
    ('O1001', 'A', '配送中'),
    ('O1002', 'B', '已送达');
