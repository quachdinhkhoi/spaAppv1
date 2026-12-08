import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'spa-management-ou-cnpm-2026-secret-key')
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL","mysql+pymysql://root:root@localhost/spadb?charset=utf8mb4")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["PAGE_SIZE"] = 8

db = SQLAlchemy(app=app)
# login = LoginManager(app=app)
# login.login_view = 'login_view'
# login.login_message = 'Vui lòng đăng nhập để tiếp tục!'
# login.login_message_category = 'warning'
