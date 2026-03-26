# app.py
from flask import Flask, render_template, request, jsonify, url_for, redirect
from models.employee_model import db, Employee
from datetime import datetime
from models.activity import Activity

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:12345@localhost/SparkLeaf_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)


with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/manage')
def manage():
    employees = Employee.query.all()
    return render_template('manage.html', employees=employees)

def generate_emp_id():
    last_emp = Employee.query.order_by(Employee.id.desc()).first()
    if last_emp:
        last_id = int(last_emp.emp_id[3:])  # Assuming format EMP001
        new_id = f"SPL{last_id + 1:03d}"
    else:
        new_id = "SPL001"
    return new_id

@app.route('/generate_emp_id')
def get_emp_id():
    emp_id = generate_emp_id()
    return jsonify({'emp_id': emp_id})

# Add employee
@app.route('/add_employee', methods=['POST'])
def add_employee():
    data = request.get_json()
    try:
        new_emp = Employee(
            emp_id=data['emp_id'],
            name=data['name'],
            email=data['email'],
            department=data['department'],
            role=data['role'],
            joining_date=datetime.strptime(data['joining_date'], '%Y-%m-%d'),
            salary=float(data['salary']),
            status=data['status']
        )
        db.session.add(new_emp)
        db.session.commit()
        
        # Log "Added" activity
        activity = Activity(
            action="Added",
            employee_name=new_emp.name,
            department=new_emp.department
        )
        db.session.add(activity)
        db.session.commit()
        
        return jsonify({'success': True})
    except Exception as e:
        print("Error adding employee:", e)
        return jsonify({'success': False})


# Update employee
@app.route('/update_employee/<int:id>', methods=['PUT'])
def update_employee(id):
    emp = Employee.query.get(id)
    if not emp:
        return jsonify({'message': 'Employee not found!'}), 404

    data = request.get_json()
    try:
        emp.name = data['name']
        emp.email = data['email']
        emp.department = data['department']
        emp.role = data['role']
        emp.joining_date = datetime.strptime(data['joining_date'], '%Y-%m-%d')
        emp.salary = float(data['salary'])
        emp.status = data['status']

        db.session.commit()

        # Log "Updated" activity
        activity = Activity(
            action="Updated",
            employee_name=emp.name,
            department=emp.department
        )
        db.session.add(activity)
        db.session.commit()

        return jsonify({'message': 'Employee updated successfully!'})
    except Exception as e:
        print("Error updating employee:", e)
        return jsonify({'message': 'Failed to update employee'}), 500



# Delete employee
@app.route('/delete_employee/<int:id>', methods=['DELETE'])
def delete_employee(id):
    emp = Employee.query.get(id)
    if not emp:
        return jsonify({'message': 'Employee not found!'}), 404
    try:
        # Log "Deleted" activity BEFORE deleting
        activity = Activity(
            action="Deleted",
            employee_name=emp.name,
            department=emp.department
        )
        db.session.add(activity)
        db.session.commit()

        # Now delete employee
        db.session.delete(emp)
        db.session.commit()

        return jsonify({'message': 'Employee deleted successfully!'})
    except Exception as e:
        db.session.rollback()
        print("Error deleting employee:", e)
        return jsonify({'message': 'Failed to delete employee!'}), 500


    
# Dashboard
# ---------------- Dashboard ----------------
@app.route('/dashboard')
def dashboard():
    employees = Employee.query.all()
    total_employees = len(employees)
    total_salary = sum(emp.salary for emp in employees)
    total_departments = len(set(emp.department for emp in employees))
    total_roles = len(set(emp.role for emp in employees))
    avg_salary = total_salary / total_employees if total_employees > 0 else 0

    # Recent 5 activities
    recent_activities = Activity.query.order_by(Activity.date.desc()).limit(5).all()

    # Department-wise salary & employee count
    department_salary = {}
    department_counts = {}
    for emp in employees:
        department_salary.setdefault(emp.department, 0)
        department_counts.setdefault(emp.department, 0)
        department_salary[emp.department] += emp.salary
        department_counts[emp.department] += 1

    return render_template(
        'dashboard.html',
        total_employees=total_employees,
        total_departments=total_departments,
        total_roles=total_roles,
        avg_salary=avg_salary,
        total_salary=total_salary,
        recent_activities=recent_activities
    )


# Money Conversion 
def format_money(amount):
    if amount >= 10**7:
        value = amount / 10**7
        if value % 1 == 0:
            return f"₹{int(value)}Cr"
        else:
            return f"₹{value:.1f}Cr"
    elif amount >= 10**5:
        value = amount / 10**5
        if value % 1 == 0:
            return f"₹{int(value)}L"
        else:
            return f"₹{value:.1f}L"
    elif amount >= 10**3:
        value = amount / 10**3
        if value % 1 == 0:
            return f"₹{int(value)}K"
        else:
            return f"₹{value:.1f}K"
    else:
        return f"₹{int(amount)}"

app.jinja_env.globals.update(format_money=format_money)

# Pie Chart 
@app.route('/salary_data')
@app.route('/salary_data')
def salary_data():
    employees = Employee.query.all()
    
    data = {}
    for emp in employees:
        if emp.department not in data:
            data[emp.department] = {"total_salary": 0, "employee_count": 0}
        data[emp.department]["total_salary"] += emp.salary
        data[emp.department]["employee_count"] += 1

    return jsonify(data)


@app.route('/logout')
def logout():
    # If you don’t have login sessions yet, just redirect to home for now
    return redirect(url_for('home'))



if __name__ == '__main__':
    app.run(debug=True)
