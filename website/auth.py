from flask import Blueprint, render_template, request, flash, redirect, url_for, session,jsonify
from .models import *
from werkzeug.security import generate_password_hash, check_password_hash
from . import db   ##means from __init__.py import db
from flask_login import login_user, login_required, logout_user, current_user
import json
import datetime
import random

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user:
            if check_password_hash(user.password, password):
                flash('登入成功!', category='success')
                login_user(user, remember=True)
                return redirect(url_for('auth.succsess_login'))
            else:
                flash('帳號或密碼錯誤', category='error')
        else:
            flash('帳戶不存在', category='error')
    elif current_user:
        try:
            if current_user.enabled == "True":
                logout_user()
                return redirect('shop')
        except:
            return render_template("login.html", user=current_user)
    else:
        return render_template("login.html", user=current_user)

@auth.route('/Succesfull-Login')
def succsess_login():
    return render_template("Succsesful_login.html")


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully!', category='success')
    return redirect(url_for('auth.login'))

@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if request.method == 'POST':
        email = request.form.get('email')
        first_name = request.form.get('firstName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')

        #checking for validation
        if len(email) < 4:
            flash('Email must be greater than 3 characters', category='error')
        elif len(first_name) <2:
            flash('First name must be greater than 1 character', category='error')
        elif password1 != password2:
            flash("Passwords don't match", category='error')
        elif len(password1) < 7:
            flash('Passwords must be at least 7 characters', category='error')
        else:
            #add user to database
            new_user = User(email=email, first_name=first_name, password=generate_password_hash(password1, method='pbkdf2:sha256'))
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user, remember=True)
            flash('Acount created!', category='success')
            flash('Account created!', category='success')
            return redirect(url_for('auth.login'))
    
    return render_template("sign_up.html", user=current_user)

@auth.route('/shop')
def shop():
    product = Product.query.all()
    lgin = "登入"
    try:
        if current_user.enabled == "True":
            lgin = "登出"
    except:
        logout_user()
    return render_template("product_caller.html", product=product, lgin=lgin)
@auth.route('/product_info/<res>')
def pd(res):
    lgin = "登入"
    try:
        if current_user.enabled == "True":
            lgin = "登出"
    except:
        logout_user()
    try:
        product = Product.query.get(res)
        return render_template("Product_info.html", product=product, lgin=lgin)
    except:
        return render_template("index.html")
@auth.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    product_id = request.form.get('product_id')
    if 'cart' not in session:
        session['cart'] = []
    # Add the product_id to the cart_items list
    # product = Product.query.get(product_id)
    session['cart'].append(product_id)
    session.modified = True
    return redirect('/Shopping-cart')

@auth.route('/Shopping-cart', methods=['POST', 'GET'])
def Shopping_Cart():
    # Pass the cart_items list to the auth.html template

    if request.method == 'POST':
        try:
            delete = request.form.get('delete')
            if 'cart' in session:
                session['cart'].remove(delete)
                session.modified = True
        except:
            session['cart'] = []
    cart_items = []
    total_price = 0
    cart = session.get('cart', [])  # Use get() method with a default value of an empty list
    for item in cart:
        product = Product.query.get(item)
        cart_items.append(product)
        total_price += product.price
    lgin = "登入"
    try:
        if current_user.enabled == "True":
            lgin = "登出"
    except:
        logout_user()
    return render_template('Shopping_cart.html', cart_items=cart_items, total_price=total_price, lgin=lgin)


@auth.route('/add-product', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        product_name = request.form.get('product_name')
        price = request.form.get('price')
        image_path = request.form.get('image_path')
        carbon_footprint = request.form.get('carbon_footprint')
        #add product to database
        new_product = Product(product_name=product_name, price=price, image_path=image_path, carbon_footprint=carbon_footprint)
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('auth.shop'))

    return render_template('add_products.html')

@auth.route('/Payment')
def Payment():
    cart_items = []
    total_price = 0
    cart = session.get('cart', [])  # Use get() method with a default value of an empty list
    lgin = "登入"
    try:
        if current_user.enabled == "True":
            lgin = "登出"
    except:
        logout_user()
    for item in cart:
        product = Product.query.get(item)
        cart_items.append(product)
        total_price += product.price
    return render_template('Payment.html', cart_items=cart_items, total_price=total_price, lgin=lgin)

@auth.route('/api/purchase', methods=['POST'])
def purchase():
    cart_items = []
    total_price = 0
    nowtime = datetime.datetime.now()
    dates = str(nowtime.year + nowtime.month + nowtime.day)
    ds = "0"
    cart = session.get('cart', [])  # Use get() method with a default value of an empty list
    for item in cart:
        product = Product.query.get(item)
        cart_items.append({"pid":product.id, "price":product.price, "pname":product.product_name})
        total_price += product.price
    totals = str(int(total_price) - int(ds))
    try:
        if current_user.enabled == "True":
            lgin = "登出"
            if int(total_price) > 0:
                dt = {"item": []}
                dt["item"] = cart_items
                rd = random.randint(1111, 9999)
                oid = dates + str(rd)
                uid = current_user.email
                neworder = Orders(oid=oid, uid=uid, status="checking", price=total_price, discount=ds, total=totals,
                                  date=dates, dt=str(dt))
                db.session.add(neworder)
                db.session.commit()
                session.pop("cart", None)
                res = {'res': 'true', 'goto': '/Payment-Successfull'}
                return jsonify(res)
        else:
            logout_user()
            res = {'res': 'false', 'goto': '/login'}
            return jsonify(res)
    except:
        logout_user()
        res = {'res': 'false', 'goto': '/login'}
        return jsonify(res)
    else:
        res = {'res': 'false', 'goto': '/login'}
        return jsonify(res)

@auth.route('/Payment-Successfull')
def Purchase_Completed():
    lgin = "登入"
    try:
        if current_user.enabled == "True":
            lgin = "登出"
    except:
        logout_user()
    return render_template('Thanks_Purchase.html', lgin=lgin)

@auth.route('/manage')
def manage():
    if current_user.grade == "admin":
        print(current_user.grade)
        return render_template('manage.html')
    else:
        return redirect(url_for('shop'))
@auth.route('/api/guserdt', methods=['POST'])
def getdata():
    if current_user.grade == "admin":
        userdata = User.query.all()
        size = len(userdata)
        print(userdata)
        ud = []
        for i in userdata:
            ud.append([i.id,i.email,i.first_name,i.enabled,i.grade,i.datas])
        res = {'res': 'true', 'data': ud, 'size': size}
        print(res)
        return jsonify(res)

