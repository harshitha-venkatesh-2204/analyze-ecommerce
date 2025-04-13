import psycopg2
from decimal import Decimal

# Connect to PostgreSQL
postgres_conn = psycopg2.connect(
    host="database-2.cdwyykwsg52f.us-east-1.rds.amazonaws.com",
    port="5432",
    database="ecommerce",
    user="postgres",
    password="infsci2711"
)
postgres_cur = postgres_conn.cursor()

# Function to fetch existing identifiers from a table
def get_existing_ids(schema_name, table_name, id_column):
    postgres_cur.execute(f"SELECT {id_column} FROM {schema_name}.{table_name}")
    existing_ids = [row[0] for row in postgres_cur.fetchall()]
    return existing_ids

# Function to fetch column names from a table
def get_column_names(schema_name, table_name):
    postgres_cur.execute(f"SELECT * FROM {schema_name}.{table_name} LIMIT 0")
    column_names = ", ".join([desc.name for desc in postgres_cur.description])
    return column_names
# Function to update tables in the data warehouse
def update_dw_table(schema_name, table_name, id_column, select_query, insert_values, id_type_conversion=None):
    existing_ids = get_existing_ids(schema_name, table_name, id_column)
    postgres_cur.execute(select_query)
    if id_type_conversion:
        new_data = [row for row in postgres_cur.fetchall() if id_type_conversion(row[0]) not in existing_ids]
    else:
        new_data = [row for row in postgres_cur.fetchall() if row[0] not in existing_ids]

    if new_data:
        column_names = get_column_names(schema_name, table_name)
        value_placeholders = ", ".join(["%s"] * len(insert_values(new_data[0])))
        insert_query = f"INSERT INTO {schema_name}.{table_name} ({column_names}) VALUES ({value_placeholders})"
        postgres_cur.executemany(insert_query, new_data)
        postgres_conn.commit()

# Update data warehouse tables
update_dw_table(
    "olap",
    "product_details_dim",
    "product_id",
    """
    SELECT p.product_id, p.product_name_length, p.product_category_name, AVG(oi.price) AS avg_price
    FROM public.products p
    JOIN public.order_items oi ON p.product_id = oi.product_id
    GROUP BY p.product_id, p.product_name_length, p.product_category_name
    """,
    lambda row: (row[0], row[1], row[2], Decimal(row[3]))
)

update_dw_table(
    "olap",
    "customer_dim",
    "customer_id",
    "SELECT customer_id, customer_zip_code_prefix FROM public.customers",
    lambda row: (row[0], row[1])
)

update_dw_table(
    "olap",
    "order_details_dim",
    "order_id",
    "SELECT order_id, order_purchase_timestamp, order_delivered_customer_date, order_estimated_delivery_date, order_status FROM public.orders",
    lambda row: row
)

update_dw_table(
    "olap",
    "location_details_dim",
    "id",
    "SELECT geolocation_id, geolocation_city, geolocation_state FROM public.geolocations",
    lambda row: (row[0], row[1], row[2]),
    id_type_conversion=int
)

# Close connection
postgres_cur.close()
postgres_conn.close()