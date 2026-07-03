from flask_login import UserMixin
from . import db
from sqlalchemy import *
import sqlite3

DB_NAME = "database.db"
engine = create_engine(f'sqlite:///{DB_NAME}')

class User(db.Model, UserMixin):
  id = db.Column(db.Integer, primary_key=True)
  email = db.Column(db.String(200), unique=True)
  password = db.Column(db.String(200))
  first_name = db.Column(db.String(200))
  grade = db.Column(db.String(200))
  enabled = db.Column(db.String(200))
  datas = db.Column(db.String(5000))

  #Define all the columns / layout
  # #Set primary key (to diferenciate users / data)
  #Link cart to customer database
  #cart = db.relationship('referenced table class - look at many to one relationships')


class Product(db.Model):
  id = db.Column(db.Integer, primary_key=True)
  product_name = db.Column(db.String(100))
  price = db.Column(db.Float)
  image_path = db.Column(db.String(100))
  carbon_footprint = db.Column(db.Integer)

class Orders(db.Model):
  oid = db.Column(db.String(50), primary_key=True)
  uid = db.Column(db.String(50))
  status = db.Column(db.String(50))
  price = db.Column(db.String(20))
  discount = db.Column(db.String(50))
  total = db.Column(db.String(50))
  date = db.Column(db.String(50))
  dt = db.Column(db.String(5000))