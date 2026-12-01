
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify
)
from database import get_all_students, add_student, get_student_by_id, update_student, search_students, delete_student
import re
import os
from dotenv import load_dotenv
from psycopg.errors import UniqueViolation
from werkzeug.security import check_password_hash
from functools import wraps


# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is not configured!")


# Admin authentication decorator
def admin_required(view_function):
    @wraps(view_function)
    def decorated_function(*args, **kwargs):
        if session.get("is_admin") is not True:
            flash("Please log in as admin first!", "error")
            return redirect(url_for("admin_login"))

        return view_function(*args, **kwargs)

    return decorated_function





# API authentication decorator
def api_admin_required(view_function):
    @wraps(view_function)
    def decorated_function(*args, **kwargs):

        if session.get("is_admin") is not True:
            return jsonify({
                "success": False,
                "message": "Admin authentication required!"
            }), 401

        return view_function(*args, **kwargs)

    return decorated_function




# Admin login
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if session.get("is_admin") is True:
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin_username = os.getenv("ADMIN_USERNAME")
        admin_password_hash = os.getenv("ADMIN_PASSWORD_HASH")

        if (
            username == admin_username
            and admin_password_hash
            and check_password_hash(admin_password_hash, password)
        ):
            session.clear()
            session["is_admin"] = True

            flash("Admin login successful!", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password!", "error")

    return render_template("admin/admin_login.html")


# Admin dashboard
@app.route("/admin")
@admin_required
def admin_dashboard():

    students = get_all_students()

    return render_template(
        "admin/admin_dashboard.html",
        students=students
    )


# Admin logout
@app.route("/admin/logout", methods=["POST"])
@admin_required
def admin_logout():

    session.clear()

    flash("You have been logged out successfully!", "success")

    return redirect(url_for("admin_login"))


# Home page
@app.route("/")
def home():

    
    students = get_all_students()

    return render_template(
        "home.html",
        students=students
    )


# Display all students or open the matching student's details
@app.route("/students")
def student_list():

    search_term = request.args.get("q", "").strip()

    if search_term:
        students = search_students(search_term)

        if len(students) == 1:
            return redirect(
                url_for("view_student", student_id=students[0]["id"])
            )
    else:
        students = get_all_students()

    return render_template(
        "students/student_list.html",
        students=students,
        search_term=search_term
    )


# View student details
@app.route("/students/view/<int:student_id>")
def view_student(student_id):

    student = get_student_by_id(student_id)

    if student is None:
        flash("Student not found!", "error")
        return redirect(url_for("student_list"))

    return render_template(
        "students/student_detail.html",
        student=student
    )


# Edit student - Admin only
@app.route("/students/edit/<int:student_db_id>", methods=["GET", "POST"])
@admin_required
def edit_student(student_db_id):

    student = get_student_by_id(student_db_id)

    if student is None:
        flash("Student not found!", "error")
        return redirect(url_for("student_list"))

    if request.method == "POST":

        student_id = request.form.get("student_id", "").strip()
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        course = request.form.get("course", "").strip()
        email = request.form.get("email", "").strip()
        marks = request.form.get("marks", "").strip()

        try:
            age = int(age)

            if age <= 0:
                raise ValueError

        except ValueError:
            flash("Please enter a valid age!", "error")
            return redirect(url_for("edit_student", student_db_id=student_db_id))

        if not all([student_id, name, age, course, email, marks]):
            flash("All fields are required!", "error")
            return redirect(url_for("edit_student", student_db_id=student_db_id))

        # Email validation
        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(email_pattern, email):
            flash("Please enter a valid email address!", "error")
            return redirect(url_for("edit_student", student_db_id=student_db_id))

        # Marks validation
        try:
            marks = float(marks)

            if not 0 <= marks <= 100:
                raise ValueError

        except ValueError:
            flash("Marks must be between 0 and 100!", "error")
            return redirect(url_for("edit_student", student_db_id=student_db_id))

        # Update database
        try:
            update_student(
                student_db_id,
                student_id,
                name,
                age,
                course,
                email,
                marks
            )

        except UniqueViolation:
            flash("Student ID already exists!", "error")
            return redirect(url_for("edit_student", student_db_id=student_db_id))

        flash("Student details updated successfully!", "success")

        return redirect(url_for("view_student", student_id=student_db_id))

    return render_template(
        "students/edit_student.html",
        student=student
    )


# Delete student - Admin only
@app.route("/students/delete/<int:student_db_id>", methods=["POST"])
@admin_required
def delete_student_page(student_db_id):

    student = get_student_by_id(student_db_id)

    if student is None:
        flash("Student not found!", "error")
        return redirect(url_for("student_list"))

    delete_student(student_db_id)

    flash("Student deleted successfully!", "success")

    return redirect(url_for("student_list"))


# Add student - Admin only
@app.route("/students/add", methods=["GET", "POST"])
@admin_required
def add_student_page():

    if request.method == "POST":

        # Get form values
        student_id = request.form.get("student_id", "").strip()
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        course = request.form.get("course", "").strip()
        email = request.form.get("email", "").strip()
        marks = request.form.get("marks", "").strip()

        # Check required fields
        if not all([student_id, name, age, course, email, marks]):
            flash("All fields are required!", "error")
            return redirect(url_for("add_student_page"))

        # Validate age
        try:
            age = int(age)

            if age <= 0:
                raise ValueError

        except ValueError:
            flash("Please enter a valid age!", "error")
            return redirect(url_for("add_student_page"))

        # Validate email
        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(email_pattern, email):
            flash("Please enter a valid email address!", "error")
            return redirect(url_for("add_student_page"))

        # Validate marks
        try:
            marks = float(marks)

            if not 0 <= marks <= 100:
                raise ValueError

        except ValueError:
            flash("Marks must be between 0 and 100!", "error")
            return redirect(url_for("add_student_page"))

        # Save student record
        try:
            add_student(student_id, name, age, course, email, marks)

        except UniqueViolation:
            flash("Student ID already exists!", "error")
            return redirect(url_for("add_student_page"))

        flash("Student added successfully!", "success")

        return redirect(url_for("student_list"))

    return render_template("students/add_student.html")





# REST API - Get all students
@app.route("/api/students", methods=["GET"])
def api_get_students():

    students = get_all_students()

    student_list = []

    for student in students:
        student_data = dict(student)

        # Convert Decimal to float for JSON
        if student_data.get("marks") is not None:
            student_data["marks"] = float(student_data["marks"])

        # Convert datetime to string for JSON
        if student_data.get("created_at") is not None:
            student_data["created_at"] = student_data["created_at"].isoformat()

        student_list.append(student_data)

    return jsonify({
        "success": True,
        "students": student_list
    }), 200







# REST API - Get one student by ID
@app.route("/api/students/<int:student_id>", methods=["GET"])
def api_get_student(student_id):

    student = get_student_by_id(student_id)

    if student is None:
        return jsonify({
            "success": False,
            "message": "Student not found!"
        }), 404

    student_data = dict(student)

    # Convert Decimal to float for JSON
    if student_data.get("marks") is not None:
        student_data["marks"] = float(student_data["marks"])

    # Convert datetime to string for JSON
    if student_data.get("created_at") is not None:
        student_data["created_at"] = student_data["created_at"].isoformat()

    return jsonify({
        "success": True,
        "student": student_data
    }), 200






# REST API - Add a new student
@app.route("/api/students", methods=["POST"])
@api_admin_required
def api_add_student():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Please send valid JSON data!"
        }), 400

    student_id = str(data.get("student_id", "")).strip()
    name = str(data.get("name", "")).strip()
    age = data.get("age")
    course = str(data.get("course", "")).strip()
    email = str(data.get("email", "")).strip()
    marks = data.get("marks")

    if not all([student_id, name, age is not None, course, email, marks is not None]):
        return jsonify({
            "success": False,
            "message": "All fields are required!"
        }), 400

    try:
        age = int(age)
        if age <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Please enter a valid age!"
        }), 400

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.match(email_pattern, email):
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address!"
        }), 400

    try:
        marks = float(marks)
        if not 0 <= marks <= 100:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Marks must be between 0 and 100!"
        }), 400

    try:
        add_student(student_id, name, age, course, email, marks)
    except UniqueViolation:
        return jsonify({
            "success": False,
            "message": "Student ID already exists!"
        }), 409

    return jsonify({
        "success": True,
        "message": "Student added successfully!"
    }), 201












# REST API - Update an existing student
@app.route("/api/students/<int:student_id>", methods=["PUT"])
@api_admin_required
def api_update_student(student_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Please send valid JSON data!"
        }), 400

    student = get_student_by_id(student_id)

    if student is None:
        return jsonify({
            "success": False,
            "message": "Student not found!"
        }), 404

    student_id_value = str(data.get("student_id", "")).strip()
    name = str(data.get("name", "")).strip()
    age = data.get("age")
    course = str(data.get("course", "")).strip()
    email = str(data.get("email", "")).strip()
    marks = data.get("marks")

    if not all([
        student_id_value, name, age is not None,
        course, email, marks is not None
    ]):
        return jsonify({
            "success": False,
            "message": "All fields are required!"
        }), 400

    try:
        age = int(age)
        if age <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Please enter a valid age!"
        }), 400

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.match(email_pattern, email):
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address!"
        }), 400

    try:
        marks = float(marks)
        if not 0 <= marks <= 100:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Marks must be between 0 and 100!"
        }), 400

    try:
        update_student(
            student_id,
            student_id_value,
            name,
            age,
            course,
            email,
            marks
        )
    except UniqueViolation:
        return jsonify({
            "success": False,
            "message": "Student ID already exists!"
        }), 409

    return jsonify({
        "success": True,
        "message": "Student updated successfully!"
    }), 200













# REST API - Delete a student
@app.route("/api/students/<int:student_id>", methods=["DELETE"])
@api_admin_required
def api_delete_student(student_id):

    student = get_student_by_id(student_id)

    if student is None:
        return jsonify({
            "success": False,
            "message": "Student not found!"
        }), 404

    delete_student(student_id)

    return jsonify({
        "success": True,
        "message": "Student deleted successfully!"
    }), 200











if __name__ == "__main__":
    app.run(debug=True)
