# Student Management System

A web-based Student Management System developed using Python Flask and PostgreSQL. The application allows administrators to manage student records through a simple interface and provides REST API endpoints for student data operations.

## 1. Project Overview

The Student Management System is designed to simplify student record management. It provides functionality to add, view, update, delete, and search student records.

The application includes administrator authentication, input validation, PostgreSQL database integration, and REST API functionality.

## 2. Features

### Admin Authentication

- Secure administrator login.
- Session-based authentication.
- Restricted access to administrative operations.
- Password hash verification.

### Student Management

- Add new student records.
- View all student records.
- View individual student details.
- Update existing student information.
- Delete student records.
- Search students by name or Student ID.

### Input Validation

- Required field validation.
- Age validation.
- Email format validation.
- Marks validation (0–100).
- Duplicate Student ID prevention.

### REST API

- Retrieve all students.
- Retrieve an individual student.
- Add student records.
- Update student records.
- Delete student records.
- JSON responses and HTTP status codes.
- Admin authentication for data modification endpoints.

## 3. Technologies Used

| Category               | Technologies             |
| ---------------------- | ------------------------ |
| Programming Language   | Python 3.11              |
| Backend Framework      | Flask 3.1                |
| Database               | PostgreSQL               |
| Database Adapter       | Psycopg 3                |
| Frontend               | HTML5, CSS3              |
| Template Engine        | Jinja2                   |
| Authentication         | Flask Sessions, Werkzeug |
| Environment Management | python-dotenv            |
| API Testing            | Postman                  |
| Database Management    | pgAdmin 4                |
| Code Editor            | Visual Studio Code       |
| Version Control        | Git and GitHub           |

## 4. Project Structure

```text
flask-student-management/
│
├── app.py
├── database.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
├── static/
│   └── css/
│       └── style.css
│
└── templates/
    ├── base.html
    ├── home.html
    │
    ├── admin/
    │   ├── admin_login.html
    │   └── admin_dashboard.html
    │
    └── students/
        ├── student_list.html
        ├── add_student.html
        ├── edit_student.html
        └── student_detail.html
```

**Note:** The `.env` file is required locally but is excluded from GitHub to protect sensitive credentials.

## 5. Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.11 or later
- PostgreSQL
- pgAdmin 4
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/Snehaks321/flask-student-management.git
```

Navigate into the project directory:

```bash
cd flask-student-management
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## 6. Database Configuration

### Step 1: Create a PostgreSQL Database

Open pgAdmin 4 and create a database named:

```text
student_management
```

### Step 2: Create the Students Table

Execute the following SQL in the Query Tool:

```sql
CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    age INTEGER,
    course VARCHAR(100),
    email VARCHAR(150),
    marks NUMERIC(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Step 3: Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration with your own values:

```env
FLASK_SECRET_KEY=your_secret_key
ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD_HASH=your_password_hash

DB_HOST=localhost
DB_NAME=student_management
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_PORT=5432
```

**Important:**

- Use your own credentials.
- Never upload `.env` to GitHub.
- Do not share your database password or Flask secret key.
- The administrator password is stored as a hash.

## 7. Running the Application

After completing the installation and database configuration, start the Flask application:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

The application should now be accessible locally.

## 8. REST API Documentation

The project provides REST API endpoints for managing student records.

| HTTP Method | Endpoint             | Description              | Access     |
| ----------- | -------------------- | ------------------------ | ---------- |
| GET         | `/api/students`      | Retrieve all students    | Public     |
| GET         | `/api/students/<id>` | Retrieve a student by ID | Public     |
| POST        | `/api/students`      | Add a new student        | Admin only |
| PUT         | `/api/students/<id>` | Update a student         | Admin only |
| DELETE      | `/api/students/<id>` | Delete a student         | Admin only |

### Example JSON Request

For adding a student using POST:

```json
{
  "student_id": "STU001",
  "name": "Anjali",
  "age": 22,
  "course": "Computer Science",
  "email": "anjali@example.com",
  "marks": 90
}
```

### API Testing

The REST API endpoints can be tested using Postman.

Test the following operations:

- GET all students.
- GET a student by ID.
- POST a new student.
- PUT to update student information.
- DELETE a student.
- Verify authentication restrictions for Guest users.

## 9. Database Integration

The application uses PostgreSQL to store student information.

The `database.py` module handles database operations, including:

- Establishing database connections.
- Fetching student records.
- Searching student records.
- Adding new students.
- Updating student information.
- Deleting student records.

Parameterized SQL queries are used to interact with the database.

## 10. Version Control

Git and GitHub are used for source code management and project version control.

**GitHub Repository:**

https://github.com/Snehaks321/flask-student-management

## 11. Future Enhancements

- Pagination for student records.
- Improved dashboard analytics.
- Role-based access control.
- Automated testing.
- Enhanced API documentation.

## 12. Author

**Sneha K S**

B.Tech Computer Science and Engineering Graduate

GitHub: https://github.com/Snehaks321

---

This project was developed as a practical implementation of Python backend development, Flask web application development, PostgreSQL database integration, and REST API development.
