import csv
import psycopg2
from psycopg2 import OperationalError, extras 
import os 


customer = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_customers_dataset.csv'
# geolocation dataset
geol = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_geolocation_dataset.csv'

# Initialize the finalGeoMap dictionary
finalGeoMap = {}

def bulk_insert_customers(connection, filepath, geolocation_map):
    """Read product data from a CSV file and insert into the database"""
    customer_i = {}
    customers = []
    with open(filepath, 'r') as file:
        reader1 = csv.DictReader(file)

        print(reader1.fieldnames)
        for row in reader1:
            if row['customer_zip_code_prefix'] in geolocation_map and row['customer_unique_id'] not in customer_i:
                customers.append((row['customer_id'], row['customer_unique_id'], row['customer_zip_code_prefix']))
                customer_i[row['customer_unique_id']] =  True  
    

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO customers (customer_id, customer_unique_id, customer_zip_code_prefix)
        VALUES (%s, %s, %s)
        ON CONFLICT (customer_id) DO NOTHING;
        """
        try:
            extras.execute_batch(cursor, insert_query, customers)
            connection.commit()
            print(f"{len(customers)} customers inserted successfully")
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
            query = "SELECT DISTINCT geolocation_id FROM geolocations;"
            cursor.execute(query)
            geolocation_zip_code_prefixes = cursor.fetchall()
            
            # Populate the dictionary with geolocation zip code prefixes
            geolocation_map = {zip_code_prefix[0]: True for zip_code_prefix in geolocation_zip_code_prefixes}
        
        bulk_insert_customers(connection, customer, geolocation_map)
        connection.close()