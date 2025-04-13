
import csv
import psycopg2
from psycopg2 import OperationalError, extras
import os

ddl_order_items = """
    CREATE TABLE order_items (
    order_id VARCHAR(255) NOT NULL,
    order_item_id INTEGER NOT NULL,
    product_id VARCHAR(255) NOT NULL,
    seller_id VARCHAR(255) NOT NULL,
    shipping_limit_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    freight_value NUMERIC(10, 2) NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (seller_id) REFERENCES sellers(seller_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id), 
    PRIMARY KEY (order_id, order_item_id, product_id)
);
"""

ddl_order = """
CREATE TABLE orders (
    order_id VARCHAR(255) PRIMARY KEY,
    customer_id VARCHAR(255) NOT NULL,
    order_status VARCHAR(50) NOT NULL,
    order_purchase_timestamp TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    order_approved_at TIMESTAMP WITHOUT TIME ZONE,
    order_delivered_carrier_date TIMESTAMP WITHOUT TIME ZONE,
    order_delivered_customer_date TIMESTAMP WITHOUT TIME ZONE,
    order_estimated_delivery_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
"""

ddl_seller = """
    CREATE TABLE sellers (
    seller_id VARCHAR PRIMARY KEY,
    seller_zip_code_prefix VARCHAR,
    FOREIGN KEY (seller_zip_code_prefix) REFERENCES geolocations(geolocation_id)
);
"""

ddl_customer = """
    CREATE TABLE customers (
    customer_id VARCHAR PRIMARY KEY,
    customer_zip_code_prefix VARCHAR,
    customer_unique_id VARCHAR UNIQUE,
    FOREIGN KEY (customer_zip_code_prefix) REFERENCES geolocations(geolocation_id)
);
"""

geo_l = """CREATE TABLE geolocations (
    geolocation_zip_code_prefix VARCHAR PRIMARY KEY,
    geolocation_lat NUMERIC(10, 7),
    geolocation_lng NUMERIC(10, 7),
    geolocation_city VARCHAR,
    geolocation_state VARCHAR
);
"""

customer_fet = """
SELECT geolocation_zip_code_prefix FROM geolocations;
"""

def create_connection():
    """Create a database connection using psycopg2"""
    try:
        conn = psycopg2.connect(
            dbname='ecommerce',
            user='postgres',
            host='database-2.cdwyykwsg52f.us-east-1.rds.amazonaws.com',
            password='infsci2711',
            port='5432'
        )
        print("Connection to PostgreSQL DB successful")
        return conn
    except OperationalError as e:
        print(f"The error '{e}' occurred")
        return None

def execute_query(connection, query):
    """Execute a single query using the given connection"""
    with connection.cursor() as cursor:
        try:
            cursor.execute(query)
            connection.commit()
            print("Query executed successfully")
        except OperationalError as e:
            print(f"The error '{e}' occurred")

def bulk_insert_products(connection, filepath, otpath):
    """Read product data from a CSV file and insert into the database"""
    with open(filepath, 'r') as file, open(otpath, 'r') as mapper:
        reader1 = csv.DictReader(file)
        reader2 = csv.DictReader(mapper)

        print(reader1.fieldnames)

        productMap = {mapr['\ufeffproduct_category_name' if '\ufeffproduct_category_name' in mapr else 'product_category_name']: mapr['product_category_name_english'] for mapr in reader2}
        products = [(row['product_id'], productMap.get(row['product_category_name'], row['product_category_name']), row['product_name_length'], row['product_description_length'], row['product_photos_qty'], row['product_weight_g'], row['product_length_cm'], row['product_height_cm'], row['product_width_cm']) for row in reader1]

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO products (product_id, product_category_name, product_name_length, product_description_length, product_photos_qty, product_weight_g, product_length_cm, product_height_cm, product_width_cm)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (product_id) DO NOTHING;
        """
        try:
            extras.execute_batch(cursor, insert_query, products)
            connection.commit()
            print(f"{len(products)} products inserted successfully")
        except Exception as e:  
            print(f"The error '{e}' occurred")

def bulk_insert_sellers(connection, filepath):
    """Read product data from a CSV file and insert into the database"""
    with open(filepath, 'r') as file:
        reader1 = csv.DictReader(file)

        print(reader1.fieldnames)
        sellers = [(row['seller_id'], row['seller_zip_code_prefix'], row['seller_city'], row['seller_state']) for row in reader1]

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO sellers (seller_id, seller_zip_code_prefix, seller_city, seller_state)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (seller_id) DO NOTHING;
        """
        try:
            extras.execute_batch(cursor, insert_query, sellers)
            connection.commit()
            print(f"{len(sellers)} sellers inserted successfully")
        except Exception as e:  
            print(f"The error '{e}' occurred")

def bulk_insert_geol(connection, filepath):
    """Read product data from a CSV file and insert into the database"""
    with open(filepath, 'r') as file:
        reader1 = csv.DictReader(file)

        print(reader1.fieldnames)
        geol = [(row['geolocation_zip_code_prefix'], row['geolocation_lat'], row['geolocation_lng'], row['geolocation_city'], row['geolocation_state']) for row in reader1]

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO geolocations (geolocation_zip_code_prefix, geolocation_lat, geolocation_lng, geolocation_city, geolocation_state)
        VALUES (%s, %s, %s, %s, %s)
        """
        try:
            extras.execute_batch(cursor, insert_query, geol)
            connection.commit()
            print(f"{len(geol)} sellers inserted successfully")
        except Exception as e: 
            print(f"The error '{e}' occurred")

def bulk_insert_customer(connection, filepath):
    """Read product data from a CSV file and insert into the database"""
    with open(filepath, 'r') as file:
        reader1 = csv.DictReader(file)

        print(reader1.fieldnames)
        geol = [(row['geolocation_zip_code_prefix'], row['geolocation_lat'], row['geolocation_lng'], row['geolocation_city'], row['geolocation_state']) for row in reader1]

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO geolocations (geolocation_zip_code_prefix, geolocation_lat, geolocation_lng, geolocation_city, geolocation_state)
        VALUES (%s, %s, %s, %s, %s)
        """
        try:
            extras.execute_batch(cursor, insert_query, geol)
            connection.commit()
            print(f"{len(geol)} sellers inserted successfully")
        except Exception as e:  
            print(f"The error '{e}' occurred")


if __name__ == "__main__":
    connection = create_connection()
    if connection is not None:
        filepath = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_geolocation_dataset.csv'
        otpath = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/product_category_name_translation.csv'
        
        # bulk_insert_products(connection, filepath, otpath)

        # bulk_insert_sellers(connection, filepath)

        # bulk_insert_geol(connection, filepath)

        # bulk_insert_customer(connection, filepath)

        execute_query(connection, ddl_order_items)
        
        connection.close()
