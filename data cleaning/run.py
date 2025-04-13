import psycopg2
from psycopg2 import OperationalError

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

if __name__ == "__main__":
    connection = create_connection()

    if connection is not None:
        execute_query(connection, "SELECT version();")
        connection.close()
