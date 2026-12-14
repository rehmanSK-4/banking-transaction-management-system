# Banking Transaction Management System

A Python-based banking management application built using Python, MySQL, FastAPI, HTML, CSS, and JavaScript.

## Features

- Account management
- Deposit money
- Withdraw money
- Transfer money between accounts
- Transaction history
- Transaction filtering and pagination
- Account dashboard
- Transaction summary
- REST API using FastAPI
- Input validation and error handling

## Tech Stack

- **Backend:** Python, FastAPI
- **Database:** MySQL
- **Frontend:** HTML, CSS, JavaScript
- **Database Connector:** mysql-connector-python

## Project Structure

```text
project2/
├── bank.py
├── database.py
├── main.py
├── models.py
├── README.md
├── .gitignore
└── frontend/
    ├── index.html
    ├── style.css
    └── script.js
```

## Setup and Installation

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install fastapi uvicorn mysql-connector-python
```

4. Create a MySQL database named `banking_db` and configure the required tables.
5. Set your database password as an environment variable:

```bash
export BANK_DB_PASSWORD="your_mysql_password"
```

6. Start the FastAPI server:

```bash
python -m uvicorn main:app --reload
```

7. Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

## Learning Objectives

This project demonstrates Python OOP, SQL database operations, database transactions, REST API development, and frontend-backend integration.

## Disclaimer

This is an educational portfolio project, not a production-ready banking application.