import csv
import psycopg2
from psycopg2 import OperationalError, extras 
import os



order_items = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_order_items_dataset.csv'

def bulk_insert_orders(connection, order_items, product_id_map, seller_id_map, order_id_map):
    orders = []
    """Read product data from a CSV file and insert into the database"""
    with open(order_items, 'r') as file:
        reader1 = csv.DictReader(file)
        print(reader1.fieldnames)
        for row in reader1:
            if row['product_id'] in product_id_map:
                if row['order_id'] in order_id_map:
                    if row['seller_id'] in seller_id_map:
                        orders.append((row['order_id'], row['order_item_id'], 
                                    row['product_id'], row['seller_id'],
                                        row['shipping_limit_date'] , row['price'],                        
                                        row['freight_value']))
    

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO order_items (order_id,order_item_id,product_id,seller_id,shipping_limit_date,price,freight_value)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        try:
            extras.execute_batch(cursor, insert_query, orders)
            connection.commit()
            print(f"{len(orders)} order items inserted successfully")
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
            # Fetch all geolocation_zip_code_prefixes
            query = "SELECT DISTINCT product_id FROM products;"
            cursor.execute(query)
            productIds = cursor.fetchall()

            product_id_map = {productId[0]: True for productId in productIds}

            # print(product_id_map.keys())

            query = "SELECT DISTINCT seller_id FROM sellers;"
            cursor.execute(query)
            sellerIds = cursor.fetchall()

            seller_id_map = {sellerId[0]: True for sellerId in sellerIds}

            # print(seller_id_map.keys())

            query = "SELECT DISTINCT order_id FROM orders;"
            cursor.execute(query)
            orderIds = cursor.fetchall()

            order_id_map = {orderId[0]: True for orderId in orderIds}

            # print(order_id_map.keys())

            
        bulk_insert_orders(connection, order_items, product_id_map, seller_id_map, order_id_map)
        connection.close()