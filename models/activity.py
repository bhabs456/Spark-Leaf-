# models/activity_model.py
from models.employee_model import db
from datetime import datetime

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(20))  # Added / Updated / Deleted
    employee_name = db.Column(db.String(100))
    department = db.Column(db.String(50))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="Completed")
