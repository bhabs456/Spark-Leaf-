import random
import string
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def generate_emp_id():
    """Generates a unique employee ID like SPL001, SPL002, etc."""
    last_emp = Employee.query.order_by(Employee.id.desc()).first()
    if last_emp:
        last_num = int(last_emp.emp_id.replace("SPL", ""))
        new_num = last_num + 1
    else:
        new_num = 1
    return f"SPL{new_num:03d}"  #SPL001 #SPL002 #SPL003

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    emp_id = db.Column(db.String(20), unique=True, default=generate_emp_id)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    department = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    joining_date = db.Column(db.Date, nullable=False)
    salary = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False)
