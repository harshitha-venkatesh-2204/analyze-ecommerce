from neo4j import GraphDatabase
import psycopg2

# Function to connect to PostgreSQL database
def connect_to_postgres():
    conn = psycopg2.connect(
        dbname='ecommerce',
        user='postgres',
        host='database-2.cdwyykwsg52f.us-east-1.rds.amazonaws.com',
        password='infsci2711',
        port='5432'
    )
    return conn

# Function to connect to Neo4j database
def connect_to_neo4j():
    uri = "bolt://localhost:7687"
    driver = GraphDatabase.driver(uri, auth=("neo4j", "ecommerce"))
    return driver

# Function to load data from PostgreSQL to Neo4j
def load_data(table_name):
    print(f"Transferring data from PostgreSQL table '{table_name}' to Neo4j...")
    print(f"Fetching data from PostgreSQL table '{table_name}'...")
    
    postgres_conn = connect_to_postgres()
    postgres_cursor = postgres_conn.cursor()

    neo4j_driver = connect_to_neo4j()

    try:
        postgres_cursor.execute(f"SELECT * FROM olap.{table_name}")
        records = postgres_cursor.fetchall()
        print(f"Fetched {len(records)} records from PostgreSQL")

        print(f"Loading data from table '{table_name}' into Neo4j...")

        with neo4j_driver.session() as session:
            for record in records:
                properties = dict(zip([desc[0] for desc in postgres_cursor.description], record))
                session.run(f"CREATE (:{table_name} $props)", props=properties)
        
        print(f"Data loaded from table '{table_name}' into Neo4j successfully")

    except Exception as e:
        print(f"Error transferring data from table '{table_name}' to Neo4j: {e}")

    finally:
        postgres_cursor.close()
        postgres_conn.close()
        neo4j_driver.close()

# Main function
def main():
    tables = [
        "customer_dim",
    ]

    for table in tables:
        load_data(table)

if __name__ == "__main__":
    main()
