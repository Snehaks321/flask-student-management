
import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


def get_connection():
    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=int(os.getenv("DB_PORT", "5432"))
    )

    return connection


def get_all_students():
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("SELECT * FROM students ORDER BY id")
            students = cursor.fetchall()

    return students


def search_students(search_term):
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT * FROM students
                WHERE name ILIKE %s
                OR student_id ILIKE %s
                ORDER BY id
                """,
                (f"%{search_term}%", f"%{search_term}%")
            )
            students = cursor.fetchall()

    return students


def get_student_by_id(student_id):
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                "SELECT * FROM students WHERE id = %s",
                (student_id,)
            )
            student = cursor.fetchone()

    return student


def add_student(student_id, name, age, course, email, marks):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO students
                (student_id, name, age, course, email, marks)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (student_id, name, age, course, email, marks)
            )
            return "Student added successfully!"


def update_student(student_db_id, student_id, name, age, course, email, marks):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE students
                SET student_id = %s,
                    name = %s,
                    age = %s,
                    course = %s,
                    email = %s,
                    marks = %s
                WHERE id = %s
                """,
                (student_id, name, age, course, email, marks, student_db_id)
            )


def delete_student(student_db_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM students WHERE id = %s",
                (student_db_id,)
            )

    return True
