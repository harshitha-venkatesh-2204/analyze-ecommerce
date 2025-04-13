import csv
import psycopg2
from psycopg2 import OperationalError, extras
import os

# File paths
customer = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_customers_dataset.csv'
seller = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_sellers_dataset.csv'
geol = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_geolocation_dataset.csv'

finalGeoMap = {}

with open(customer, 'r') as customerFile:
    reader1 = csv.DictReader(customerFile)
    # Update finalGeoMap with customer zip code prefixes
    for row in reader1:
        finalGeoMap[row['customer_zip_code_prefix']] = True

with open(seller, 'r') as sellerFile:
    reader2 = csv.DictReader(sellerFile)
    # Update finalGeoMap with seller zip code prefixes
    for row in reader2:
        finalGeoMap[row['seller_zip_code_prefix']] = True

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
        geolocations = []
        with open(geol, 'r') as geolF:
            reader1 = csv.DictReader(geolF)
            for row in reader1:
                zip_code_prefix = row["geolocation_zip_code_prefix"]
                if zip_code_prefix in finalGeoMap:
                    # Add the row to geolocations
                    geolocations.append((
                        zip_code_prefix,
                        row["geolocation_lat"],
                        row["geolocation_lng"],
                        row["geolocation_city"],
                        row["geolocation_state"]
                    ))
                    # Remove the zip code prefix from finalGeoMap to prevent further additions
                    del finalGeoMap[zip_code_prefix]

    with connection.cursor() as cursor:
        insert_query = """
        INSERT INTO geolocations (geolocation_zip_code_prefix, geolocation_lat, geolocation_lng, geolocation_city, geolocation_state)
        VALUES (%s, %s, %s, %s, %s)
        """
        try:
            extras.execute_batch(cursor, insert_query, geolocations)
            connection.commit()
            print(f"{len(geolocations)} products inserted successfully")
        except Exception as e:  
            print(f"The error '{e}' occurred")