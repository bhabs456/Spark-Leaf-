import requests
import random
from datetime import datetime, timedelta

def generate_random_employee(i):
    first_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Hank", "Ivy", "Jack", "Karen", "Leo"]
    last_names = ["Smith", "Doe", "Johnson", "Brown", "Davis", "Miller", "Wilson", "Moore", "Taylor", "Anderson"]
    departments = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Product"]
    roles = ["Manager", "Developer", "Analyst", "Designer", "Consultant", "Director"]
    statuses = ["Active", "On Leave", "Suspended"]

    name = f"{random.choice(first_names)} {random.choice(last_names)}"
    email = f"{name.replace(' ', '.').lower()}{i}@example.com"
    dept = random.choice(departments)
    role = random.choice(roles)
    
    # generate a random date in the last 2 years
    start_date = datetime.now() - timedelta(days=random.randint(1, 730))
    joining_date = start_date.strftime('%Y-%m-%d')
    
    salary = random.randint(40000, 150000)
    status = random.choice(statuses)

    return {
        "emp_id": f"SPL{100+i:03d}",
        "name": name,
        "email": email,
        "department": dept,
        "role": role,
        "joining_date": joining_date,
        "salary": salary,
        "status": status
    }

def main():
    base_url = "http://127.0.0.1:5000"
    print("Testing connection to simple get request...")
    try:
        requests.get(base_url)
    except Exception as e:
        print("Could not connect to the server. Make sure it's running.")
        return

    print("Inserting 20 employee entries...")
    success_count = 0
    for i in range(1, 21):
        emp_data = generate_random_employee(i)
        
        # We try to get an emp_id from the server if it supports it, but the app allows us to pass emp_id
        # Let's get the proper emp_id
        res = requests.get(f"{base_url}/generate_emp_id")
        if res.status_code == 200:
            emp_data['emp_id'] = res.json().get('emp_id')

        res = requests.post(f"{base_url}/add_employee", json=emp_data)
        if res.status_code == 200 and res.json().get('success'):
            print(f"[{i}/20] Successfully added {emp_data['name']}")
            success_count += 1
        else:
            print(f"[{i}/20] Failed to add {emp_data['name']} - Status: {res.status_code}")

    print(f"\nCompleted! {success_count}/20 entries were successfully added.")

if __name__ == '__main__':
    main()
