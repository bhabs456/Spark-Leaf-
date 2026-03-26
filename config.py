# config.py
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:12345@localhost/SparkLeaf_db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "sparkleaf-secret"