from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()



class CustomerDim(db.Model):
    __tablename__ = 'customer_dim'
    __table_args__ = {'schema': 'olap'}

    customer_id = db.Column(db.String(255), primary_key=True)
    zip_code = db.Column(db.Integer)



class FactSale(db.Model):
    __tablename__ = 'fact_sales'
    __table_args__ = {'schema': 'olap'}

    product_id = db.Column(db.ForeignKey('olap.product_details_dim.product_id'), primary_key=True, nullable=False)
    customer_id = db.Column(db.ForeignKey('olap.customer_dim.customer_id'))
    order_id = db.Column(db.ForeignKey('olap.order_details_dim.order_id'), primary_key=True, nullable=False)
    geolocation_id = db.Column(db.ForeignKey('olap.location_details_dim.id'))
    total_sales = db.Column(db.Numeric(10, 2))
    number_of_orders = db.Column(db.Integer)
    average_order_value = db.Column(db.Numeric(10, 2))
    average_order_delivery_delay = db.Column(db.Interval)

    customer = db.relationship('CustomerDim', primaryjoin='FactSale.customer_id == CustomerDim.customer_id', backref='fact_sales')
    geolocation = db.relationship('LocationDetailsDim', primaryjoin='FactSale.geolocation_id == LocationDetailsDim.id', backref='fact_sales')
    order = db.relationship('OrderDetailsDim', primaryjoin='FactSale.order_id == OrderDetailsDim.order_id', backref='fact_sales')
    product = db.relationship('ProductDetailsDim', primaryjoin='FactSale.product_id == ProductDetailsDim.product_id', backref='fact_sales')



class LocationDetailsDim(db.Model):
    __tablename__ = 'location_details_dim'
    __table_args__ = {'schema': 'olap'}

    id = db.Column(db.Integer, primary_key=True)
    city = db.Column(db.String(255))
    state = db.Column(db.String(255))



class OrderDetailsDim(db.Model):
    __tablename__ = 'order_details_dim'
    __table_args__ = {'schema': 'olap'}

    order_id = db.Column(db.String(255), primary_key=True)
    order_purchase_timestamp = db.Column(db.DateTime)
    order_delivered_customer_date = db.Column(db.DateTime)
    order_estimated_delivery_date = db.Column(db.DateTime)
    order_status = db.Column(db.String(50))



class ProductDetailsDim(db.Model):
    __tablename__ = 'product_details_dim'
    __table_args__ = {'schema': 'olap'}

    product_id = db.Column(db.String(255), primary_key=True)
    product_name = db.Column(db.String(255))
    product_category_name = db.Column(db.String(255))
    price = db.Column(db.Numeric(10, 2))
