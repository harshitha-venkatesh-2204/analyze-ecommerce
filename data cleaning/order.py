import csv
import psycopg2
from psycopg2 import OperationalError, extras
import os


order = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_orders_dataset.csv'

def bulk_insert_orders(connection, filepath, customer_id_map):
    orders = []
    """Read product data from a CSV file and insert into the database"""
    with open(filepath, 'r') as file:
        reader1 = csv.DictReader(file)
        print(reader1.fieldnames)
        "order_id","customer_id","order_status","order_purchase_timestamp","order_approved_at","order_delivered_carrier_date","order_delivered_customer_date","order_estimated_delivery_date"
        for row in reader1:
            if row['customer_id'] in customer_id_map:
                orders.append((row['order_id'], row['customer_id'], 
                            row['order_status'], row['order_purchase_timestamp'],
                                row['order_approved_at'] if row['order_approved_at'] != '' else None, row['order_delivered_carrier_date'] if row['order_delivered_carrier_date'] != '' else None,                        
                                row['order_delivered_customer_date'] if row['order_delivered_customer_date'] != '' else None, row['order_estimated_delivery_date'] if row['order_estimated_delivery_date'] != '' else None))
    

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO orders (order_id,customer_id,order_status,order_purchase_timestamp,order_approved_at,order_delivered_carrier_date,order_delivered_customer_date,order_estimated_delivery_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (order_id) DO NOTHING;
        """
        try:
            extras.execute_batch(cursor, insert_query, orders)
            connection.commit()
            print(f"{len(orders)} orders inserted successfully")
        except Exception as e:
            print(f"The error '{e}' occurred")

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
    
if __name__ == "__main__":
    connection = create_connection()
    if connection is not None:
        with connection.cursor() as cursor:

            query = "SELECT DISTINCT customer_id FROM customers;"
            cursor.execute(query)
            customerIds = cursor.fetchall()

            customer_id_map = {customerId[0]: True for customerId in customerIds}
        bulk_insert_orders(connection, order, customer_id_map)
        connection.close()   

# order_id VARCHAR(255) PRIMARY KEY,
#     customer_id VARCHAR(255) NOT NULL,
#     order_status VARCHAR(50) NOT NULL,
#     order_purchase_timestamp TIMESTAMP WITHOUT TIME ZONE NOT NULL,
#     order_approved_at TIMESTAMP WITHOUT TIME ZONE,
#     order_delivered_carrier_date TIMESTAMP WITHOUT TIME ZONE,
#     order_delivered_customer_date TIMESTAMP WITHOUT TIME ZONE,
#     order_estimated_delivery_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
#     FOREIGN KEY (customer_id) REFERENCES customers(customer_id)