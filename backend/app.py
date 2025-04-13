from decimal import Decimal
from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import desc
from dotenv import load_dotenv
import os
from datetime import datetime
from flask import request
from sqlalchemy import func, extract, text
import pymongo
import psycopg2
from bson import Decimal128 as Decimal

# Connect to MongoDB
client = pymongo.MongoClient("mongodb+srv://prajroy39:KGudYDjNVeGebLXY@cluster0.09mrxsx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
mgdb = client["ecommerce"]

from sqlalchemy import func

from models import CustomerDim, FactSale, LocationDetailsDim, OrderDetailsDim, ProductDetailsDim

# Load environment variables
load_dotenv()

# Flask app setup
app = Flask(__name__)
CORS(app)

# Database setup
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


@app.after_request
def after_request(response):
    header = response.headers
    header['Access-Control-Allow-Origin'] = '*'
    header['Access-Control-Allow-Headers']= "*"
    header['Access-Control-Allow-Methods']= "*"
    # Other headers can be added here if needed
    return response


@app.route('/', methods=['GET'])
def test():
    return jsonify({"success": True, "data": datetime.now().isoformat()}), 200


@app.route('/total_sales_per_category', methods=['GET'])
def get_total_sales_per_category():
    request.args
    query = db.session.query(
        ProductDetailsDim.product_category_name,
        func.sum(FactSale.total_sales).label('total_sales')
    ).join(
        ProductDetailsDim, FactSale.product_id == ProductDetailsDim.product_id
    )
    
    query = query.group_by(
        ProductDetailsDim.product_category_name
    ).order_by(desc("total_sales"))
    
    if not request.args.get("all"):
        query = query.limit(10)

    results = query.all()

    # Convert query results to a list of dictionaries to jsonify
    data = [
        {"product_category_name": result.product_category_name, "total_sales": float(result.total_sales)}
        for result in results
    ]

    return jsonify(data)


@app.route('/top_sales_by_month', methods=['GET'])
def get_top_sales_by_month():
    # Get month from query parameter, default to 12 if not provided
    month = request.args.get('month', '1')
    try:
        month = int(month)  # Ensure the month is an integer
        if month < 1 or month > 12:
            raise ValueError
    except ValueError:
        return jsonify({"error": "Invalid month. Please specify a month between 1 and 12."}), 400

    query = """
    WITH sales_yearly AS (
        SELECT
            fs2.total_sales,
            EXTRACT(MONTH FROM odd.order_purchase_timestamp) AS month,
            pdd.product_category_name
        FROM
            olap.fact_sales fs2
            JOIN olap.order_details_dim odd ON fs2.order_id = odd.order_id
            JOIN olap.product_details_dim pdd ON fs2.product_id = pdd.product_id
    )
    SELECT
        SUM(total_sales) AS total,
        product_category_name
    FROM
        sales_yearly
    WHERE
        month = :month
    GROUP BY
        month, product_category_name
    ORDER BY
        total DESC
    LIMIT 10;
    """
    result = db.session.execute(text(query), {'month': month})
    rows = result.fetchall()

    # Convert the results into a list of dictionaries for JSON response
    data = [
        {'total_sales': float(row[0]), 'product_category_name': row[1]}
        for row in rows
    ]
    return jsonify(data)



@app.route('/popularity', methods=['GET'])
def get_popularity():
    # Get month from query parameter, default to 12 if not provided
    month = request.args.get('month', '1')
    try:
        month = int(month)  # Ensure the month is an integer
        if month < 1 or month > 12:
            raise ValueError
    except ValueError:
        return jsonify({"error": "Invalid month. Please specify a month between 1 and 12."}), 400

    query = """
        SELECT 
            pdd.product_id,
            pdd.product_name,
            pdd.product_category_name,
            AVG(pdd.price) AS average_price,
            COUNT(fs.order_id) AS number_of_orders
        FROM 
            olap.product_details_dim pdd
        JOIN 
            olap.fact_sales fs ON pdd.product_id = fs.product_id
        GROUP BY 
            pdd.product_id, pdd.product_name
        ORDER BY 
            number_of_orders DESC, average_price DESC
        LIMIT 100;
    """
    result = db.session.execute(text(query), {'month': month})
    rows = result.fetchall()

    # Convert the results into a list of dictionaries for JSON response
    data = [
        {'pid': row[0],"pname": row[1],"cat_name":row[2].replace("_", " ").title(), "avg_price": float(row[3]),  'num_orders': row[4]}
        for row in rows
    ]
    return jsonify(data)


@app.route('/orders_per_state', methods=['GET'])
def get_orders_per_state():
    results = db.session.query(
        LocationDetailsDim.state,
        func.count(FactSale.order_id).label('num_orders')
    ).join(
        CustomerDim, FactSale.customer_id == CustomerDim.customer_id
    ).join(
        LocationDetailsDim, CustomerDim.zip_code == LocationDetailsDim.id
    ).group_by(
        LocationDetailsDim.state
    ).all()

    # Convert query results to a list of dictionaries for JSON response
    data = [
        {"state": result.state, "num_orders": result.num_orders}
        for result in results
    ]

    return jsonify(data)

@app.route('/average_delivery_delay_per_category', methods=['GET'])
def get_average_delivery_delay_per_category():
    results = db.session.query(
        ProductDetailsDim.product_category_name,
        func.avg(FactSale.average_order_delivery_delay).label('average_delivery_delay')
    ).join(
        ProductDetailsDim, FactSale.product_id == ProductDetailsDim.product_id
    ).group_by(
        ProductDetailsDim.product_category_name
    ).all()

    # Since `average_order_delivery_delay` is an interval, we convert it to a total number of seconds for serialization
    data = [
        {
            "product_category_name": result.product_category_name,
            # Assuming `average_delivery_delay` is returned as a timedelta object
            "average_delivery_delay": result.average_delivery_delay.total_seconds() if result.average_delivery_delay else None
        }
        for result in results
    ]

    return jsonify(data)

@app.route("/order_status_distribution")
def order_status_distribution():
    results = db.session.query(
        OrderDetailsDim.order_status,
        func.count(OrderDetailsDim.order_id).label('order_id')
    ).group_by(
        OrderDetailsDim.order_status
    ).all()
    print(results)
    
    return jsonify({key: val for key, val in results})


@app.route('/orders_by_year', methods=['GET'])
def get_orders_by_year():
    results = db.session.query(
        extract('year', OrderDetailsDim.order_purchase_timestamp).label('year'),
        func.count(OrderDetailsDim.order_id).label('num_orders')
    ).group_by('year').all()

    # Convert results to a list of dictionaries
    data = [{'year': int(year), 'num_orders': num_orders} for year, num_orders in results]

    return jsonify(data)


@app.route('/orders_by_month', methods=['GET'])
def get_orders_by_month():
    order_status = request.args.get("order_status")


    query = db.session.query(
        extract('month', OrderDetailsDim.order_purchase_timestamp).label('month'),
        func.count(OrderDetailsDim.order_id).label('num_orders')
    )
    if order_status:
        query = query.filter_by(order_status=order_status)
    results = query.group_by('month').all()

    # Convert results to a list of dictionaries
    data = [{'month': int(month), 'num_orders': num_orders} for month, num_orders in results]


    return jsonify(data)





@app.route("/order_status_dist_mgdb")
def order_status_mgdb():
    pipeline_3 = [
    {
        "$group": {
            "_id": "$order_status",
            "count": {"$sum": 1}
        }
    }
]
    result_3 = list(mgdb.order_details_dim.aggregate(pipeline_3))
    print(result_3)
    return jsonify({f"{x['_id']}": x['count'] for x in result_3})



if __name__ == '__main__':
    app.run(debug=True)
