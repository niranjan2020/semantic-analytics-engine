import os
import random
from datetime import datetime, timedelta
from faker import Faker
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

# We expect DATABASE_URL in .env
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    ""
)
fake = Faker()

def generate_data(num_customers=100, num_products=50, num_orders=500):
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # 1. Execute schema.sql to ensure tables exist
        with open("scripts/schema.sql", "r") as f:
            schema_sql = f.read()
            # Split by ';' to execute statements individually safely
            for statement in schema_sql.split(';'):
                if statement.strip():
                    conn.execute(text(statement))
        conn.commit()

        print("Tables created successfully.")
        
        # Clear existing data
        conn.execute(text("TRUNCATE TABLE dbo.order_items, dbo.orders, dbo.products, dbo.customers RESTART IDENTITY CASCADE;"))
        conn.commit()
        
        # 2. Generate Customers
        print("Generating customers...")
        customers = []
        for _ in range(num_customers):
            customers.append({
                "customer_name": fake.name(),
                "city": fake.city(),
                "state": fake.state(),
                "join_date": fake.date_between(start_date='-5y', end_date='today')
            })
        
        for c in customers:
            conn.execute(
                text("INSERT INTO dbo.customers (customer_name, city, state, join_date) VALUES (:customer_name, :city, :state, :join_date)"),
                c
            )
        conn.commit()

        # 3. Generate Products
        print("Generating products...")
        categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Toys"]
        brands = ["Acme", "Globex", "Initech", "Soylent", "Massive Dynamic"]
        products = []
        for _ in range(num_products):
            products.append({
                "product_name": fake.word().capitalize() + " " + fake.word().capitalize(),
                "category": random.choice(categories),
                "brand": random.choice(brands),
                "price": round(random.uniform(10.0, 500.0), 2)
            })
            
        for p in products:
            conn.execute(
                text("INSERT INTO dbo.products (product_name, category, brand, price) VALUES (:product_name, :category, :brand, :price)"),
                p
            )
        conn.commit()
        
        # 4. Generate Orders & Order Items
        print("Generating orders...")
        
        # Fetch inserted IDs
        customer_ids = [r[0] for r in conn.execute(text("SELECT customer_id FROM dbo.customers")).fetchall()]
        product_rows = conn.execute(text("SELECT product_id, price FROM dbo.products")).fetchall()
        product_dict = {r[0]: r[1] for r in product_rows}
        product_ids = list(product_dict.keys())
        
        for _ in range(num_orders):
            customer_id = random.choice(customer_ids)
            order_date = fake.date_between(start_date='-2y', end_date='today')
            
            # Create order item candidates first to calculate total amount
            num_items = random.randint(1, 5)
            items = []
            total_amount = 0
            
            for _ in range(num_items):
                p_id = random.choice(product_ids)
                qty = random.randint(1, 3)
                u_price = product_dict[p_id]
                items.append({
                    "product_id": p_id,
                    "quantity": qty,
                    "unit_price": u_price
                })
                total_amount += (qty * u_price)
                
            # Insert Order
            result = conn.execute(
                text("INSERT INTO dbo.orders (customer_id, order_date, total_amount) VALUES (:customer_id, :order_date, :total_amount) RETURNING order_id"),
                {"customer_id": customer_id, "order_date": order_date, "total_amount": round(total_amount, 2)}
            )
            order_id = result.scalar()
            
            # Insert Items
            for item in items:
                item["order_id"] = order_id
                conn.execute(
                    text("INSERT INTO dbo.order_items (order_id, product_id, quantity, unit_price) VALUES (:order_id, :product_id, :quantity, :unit_price)"),
                    item
                )
                
        conn.commit()
        print("Data generation complete!")

if __name__ == "__main__":
    generate_data()
