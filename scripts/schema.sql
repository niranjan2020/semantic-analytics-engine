-- schema.sql
-- Fictional Retail Company Schema

CREATE TABLE IF NOT EXISTS dbo.customers (
    customer_id SERIAL PRIMARY KEY,
    customer_name VARCHAR(255) NOT NULL,
    city VARCHAR(100),
    state VARCHAR(100),
    join_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS dbo.products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS dbo.orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES dbo.customers(customer_id),
    order_date DATE NOT NULL,
    total_amount DECIMAL(12, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS dbo.order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES dbo.orders(order_id),
    product_id INTEGER REFERENCES dbo.products(product_id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_customers_city ON dbo.customers(city);
CREATE INDEX IF NOT EXISTS idx_products_category ON dbo.products(category);
CREATE INDEX IF NOT EXISTS idx_products_brand ON dbo.products(brand);
CREATE INDEX IF NOT EXISTS idx_orders_date ON dbo.orders(order_date);
CREATE INDEX IF NOT EXISTS idx_orders_customer ON dbo.orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_order_items_order ON dbo.order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_order_items_product ON dbo.order_items(product_id);
