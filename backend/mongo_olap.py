import pymongo
import psycopg2
from bson import Decimal128 as Decimal


def task_mongo():

    # Connect to MongoDB
    client = pymongo.MongoClient("mongodb+srv://prajroy39:KGudYDjNVeGebLXY@cluster0.09mrxsx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
    db = client["ecommerce"]

    # Connect to PostgreSQL
    postgres_conn = psycopg2.connect(
        host="database-2.cdwyykwsg52f.us-east-1.rds.amazonaws.com",
        port="5432",
        database="ecommerce",
        user="postgres",
        password="infsci2711"
    )
    postgres_cur = postgres_conn.cursor()

    # Drop existing collections
    db.product_details_dim.drop()
    db.customer_dim.drop()
    db.order_details_dim.drop()
    db.location_details_dim.drop()

    # Create collections and define schemas
    db.create_collection("product_details_dim", validator={"$jsonSchema": {"bsonType": "object", "required": ["product_id"], "properties": {"product_id": {"bsonType": "string"}, "product_name": {"bsonType": "string"}, "product_category_name": {"bsonType": "string"}, "price": {"bsonType": "decimal"}}}})
    db.create_collection("customer_dim", validator={"$jsonSchema": {"bsonType": "object", "required": ["customer_id"], "properties": {"customer_id": {"bsonType": "string"}, "zip_code": {"bsonType": "string"}}}})
    db.create_collection("order_details_dim", validator={"$jsonSchema": {"bsonType": "object", "required": ["order_id"], "properties": {"order_id": {"bsonType": "string"}, "order_purchase_timestamp": {"bsonType": "date"}, "order_delivered_customer_date": {"bsonType": ["date","null"]}, "order_estimated_delivery_date": {"bsonType": "date"}, "order_status": {"bsonType": "string"}}}})
    db.create_collection("location_details_dim", validator={"$jsonSchema": {"bsonType": "object", "required": ["id"], "properties": {"id": {"bsonType": ["int","string"]}, "city": {"bsonType": "string"}, "state": {"bsonType": "string"}}}})

    # Load data into MongoDB collections
    postgres_cur.execute("""
        SELECT p.product_id, p.product_name_length, p.product_category_name, AVG(oi.price) AS avg_price
        FROM products p
        JOIN order_items oi ON p.product_id = oi.product_id
        GROUP BY p.product_id, p.product_name_length, p.product_category_name
    """)
    product_details_dim_data = [{"product_id": row[0], "product_name": "Product Name", "product_category_name": row[2], "price": Decimal(row[3])} for row in postgres_cur.fetchall()]
    db.product_details_dim.insert_many(product_details_dim_data)

    postgres_cur.execute("SELECT customer_id, customer_zip_code_prefix FROM customers")
    customer_dim_data = [{"customer_id": row[0], "zip_code": row[1]} for row in postgres_cur.fetchall()]
    db.customer_dim.insert_many(customer_dim_data)

    postgres_cur.execute("SELECT order_id, order_purchase_timestamp, order_delivered_customer_date, order_estimated_delivery_date, order_status FROM orders")
    order_details_dim_data = [{"order_id": row[0], "order_purchase_timestamp": row[1], "order_delivered_customer_date": row[2], "order_estimated_delivery_date": row[3], "order_status": row[4]} for row in postgres_cur.fetchall()]
    db.order_details_dim.insert_many(order_details_dim_data)

    postgres_cur.execute("SELECT geolocation_id, geolocation_city, geolocation_state FROM geolocations")
    location_details_dim_data = [{"id": row[0], "city": row[1], "state": row[2]} for row in postgres_cur.fetchall()]
    db.location_details_dim.insert_many(location_details_dim_data)

    # Close connections
    postgres_cur.close()
    postgres_conn.close()


