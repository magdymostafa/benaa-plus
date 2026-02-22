from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# إعدادات قاعدة البيانات
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'data', 'site.db')
app.config['SECRET_KEY'] = 'dev-key-123'

db = SQLAlchemy(app)

# هام جداً: استدعاء الـ routes في النهاية
from app import routes, models