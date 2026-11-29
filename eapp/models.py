from sqlalchemy import Integer, Column, String, Text, DateTime, ForeignKey,Boolean, Enum
from sqlalchemy.orm import relationship
from eapp import db, app
from flask_login import UserMixin




class User(db.Model, UserMixin):
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    phone = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(100), nullable=False)
    avatar = Column(String(100), nullable=False)
