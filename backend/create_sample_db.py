import sqlite3
import os

# Create sample database
db_path = "/app/backend/sample_company.db"

# Remove if exists
if os.path.exists(db_path):
    os.remove(db_path)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create tables
cursor.execute("""
CREATE TABLE departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    department_id INTEGER,
    salary REAL,
    hire_date TEXT,
    FOREIGN KEY (department_id) REFERENCES departments(id)
)
""")

cursor.execute("""
CREATE TABLE projects (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department_id INTEGER,
    budget REAL,
    status TEXT,
    FOREIGN KEY (department_id) REFERENCES departments(id)
)
""")

# Insert sample data
departments = [
    (1, 'Engineering', 'San Francisco'),
    (2, 'Marketing', 'New York'),
    (3, 'Sales', 'Chicago'),
    (4, 'HR', 'Austin')
]

employees = [
    (1, 'Alice Johnson', 'alice@company.com', 1, 120000, '2020-01-15'),
    (2, 'Bob Smith', 'bob@company.com', 1, 115000, '2019-03-20'),
    (3, 'Carol White', 'carol@company.com', 2, 95000, '2021-06-10'),
    (4, 'David Brown', 'david@company.com', 2, 90000, '2021-08-22'),
    (5, 'Eve Davis', 'eve@company.com', 3, 105000, '2020-11-05'),
    (6, 'Frank Miller', 'frank@company.com', 3, 98000, '2022-02-14'),
    (7, 'Grace Wilson', 'grace@company.com', 4, 85000, '2018-09-30'),
    (8, 'Henry Taylor', 'henry@company.com', 1, 130000, '2017-05-12')
]

projects = [
    (1, 'Website Redesign', 1, 250000, 'In Progress'),
    (2, 'Mobile App Development', 1, 500000, 'In Progress'),
    (3, 'Marketing Campaign Q1', 2, 150000, 'Completed'),
    (4, 'Sales Training Program', 3, 75000, 'In Progress'),
    (5, 'Employee Wellness Initiative', 4, 50000, 'Planning')
]

cursor.executemany('INSERT INTO departments VALUES (?, ?, ?)', departments)
cursor.executemany('INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?)', employees)
cursor.executemany('INSERT INTO projects VALUES (?, ?, ?, ?, ?)', projects)

conn.commit()
conn.close()

print(f"Sample database created at: {db_path}")
print("\nDatabase contains:")
print("- departments table (4 records)")
print("- employees table (8 records)")
print("- projects table (5 records)")