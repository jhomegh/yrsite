from flask import Flask, url_for
from flask_sqlalchemy import SQLAlchemy
from os import path
from flask_login import LoginManager

db = SQLAlchemy()
DB_NAME = "database.db"


def create_app():
    yrsite = Flask(__name__)
    yrsite.config['SECRET_KEY'] = 'Hyr@#!682fg'
    yrsite.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'

    #initializing database
    db.init_app(yrsite)

    from .views import views
    from .auth import auth

    yrsite.register_blueprint(views, url_prefix='/')
    yrsite.register_blueprint(auth, url_prefix='/')

    from .models import User
    
    with yrsite.app_context():
        db.create_all()

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(yrsite)

    @login_manager.user_loader
    def load_User(id):
        return User.query.get(int(id))

    
    return yrsite


def create_database(yrsite):
    if not path.exists('website/' + DB_NAME):
        db.create_all(app=yrsite)
        print('Created Database!')
