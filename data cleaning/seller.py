import csv
import psycopg2
from psycopg2 import OperationalError, extras
import os


seller = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_sellers_dataset.csv'

geol = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_geolocation_dataset.csv'

finalGeoMap = {}

def bulk_insert_sellers(connection, filepath, geolocation_map):
    """Read product data from a CSV file and insert into the database"""
    print(geolocation_map.keys())
    with open(filepath, 'r') as file:
        reader1 = csv.DictReader(file)

        print(reader1.fieldnames)
        sellers = [(row['seller_id'], row['seller_zip_code_prefix']) for row in reader1 if row['seller_zip_code_prefix'] in geolocation_map]
    
    print(sellers)

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO sellers (seller_id, seller_zip_code_prefix)
        VALUES (%s, %s)
        ON CONFLICT (seller_id) DO NOTHING;
        """
        try:
            extras.execute_batch(cursor, insert_query, sellers)
            connection.commit()
            print(f"{len(sellers)} sellers inserted successfully")
        except Exception as e:
            print(f"Error aya: '{e}'")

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
            query = "SELECT DISTINCT geolocation_id FROM geolocations;"
            cursor.execute(query)
            geolocation_zip_code_prefixes = cursor.fetchall()
            
            geolocation_map = {zip_code_prefix[0]: True for zip_code_prefix in geolocation_zip_code_prefixes}
        
        bulk_insert_sellers(connection, seller, geolocation_map)
        connection.close()