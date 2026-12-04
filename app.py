import os
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, jsonify, session
)
from dotenv import load_dotenv

from database import get_connection, initialize_database


# Load credentials from .env
load_dotenv()

app = Flask(__name__)

# Secure configuration
app.secret_key = os.getenv("SECRET_KEY")

STAFF_USERNAME = os.getenv("STAFF_USERNAME")
STAFF_PASSWORD = os.getenv("STAFF_PASSWORD")

# Check whether environment variables are available
if not app.secret_key or not STAFF_USERNAME or not STAFF_PASSWORD:
    raise RuntimeError("Missing configuration. Check your .env file.")


# Initialize database
initialize_database()


# Service configuration
service_prefixes = {
    "General Consultation": "GEN",
    "Dental Consultation": "DEN",
    "Blood Testing": "BLD"
}


# Protect staff-only pages and actions
def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("staff_logged_in"):
            return redirect(url_for("staff_login"))

        return function(*args, **kwargs)

    return wrapper


# Get all customers in a department
def get_service_queue(service):

    connection = get_connection()

    customers = connection.execute(
        """
        SELECT * FROM queue
        WHERE service = ?
        ORDER BY id ASC
        """,
        (service,)
    ).fetchall()

    connection.close()

    return customers


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Staff login
@app.route("/staff-login", methods=["GET", "POST"])
def staff_login():

    if session.get("staff_logged_in"):
        return redirect(url_for("staff_dashboard"))

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == STAFF_USERNAME and password == STAFF_PASSWORD:

            session.clear()
            session["staff_logged_in"] = True

            return redirect(url_for("staff_dashboard"))

        return render_template(
            "login.html",
            error="Invalid username or password. Please try again."
        )

    return render_template("login.html")


# Staff logout
@app.route("/staff-logout")
@login_required
def staff_logout():

    session.clear()

    return redirect(url_for("staff_login"))


# Generate token
@app.route("/generate", methods=["POST"])
def generate_token():

    service = request.form.get("service")

    if service not in service_prefixes:
        return "Invalid service selected", 400

    connection = get_connection()

    latest = connection.execute(
        """
        SELECT token FROM queue
        WHERE service = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (service,)
    ).fetchone()

    if latest:
        number = int(latest["token"][3:]) + 1
    else:
        number = 1

    prefix = service_prefixes[service]
    token = f"{prefix}{number:03d}"

    cursor = connection.execute(
        """
        INSERT INTO queue (token, service, status)
        VALUES (?, ?, 'Waiting')
        """,
        (token, service)
    )

    customer_id = cursor.lastrowid

    position = connection.execute(
        """
        SELECT COUNT(*) FROM queue
        WHERE service = ?
        AND status = 'Waiting'
        AND id <= ?
        """,
        (service, customer_id)
    ).fetchone()[0]

    connection.commit()
    connection.close()

    token_data = {
        "token": token,
        "service": service,
        "status": "Waiting",
        "position": position
    }

    return render_template(
        "token.html",
        token_data=token_data,
        position=position
    )


# Find token details
def get_token_details(token):

    connection = get_connection()

    customer = connection.execute(
        "SELECT * FROM queue WHERE token = ?",
        (token,)
    ).fetchone()

    if customer is None:
        connection.close()
        return None

    position = 0

    if customer["status"] == "Waiting":

        position = connection.execute(
            """
            SELECT COUNT(*) FROM queue
            WHERE service = ?
            AND status = 'Waiting'
            AND id <= ?
            """,
            (customer["service"], customer["id"])
        ).fetchone()[0]

    estimated_wait = position * 10

    token_data = {
        "token": customer["token"],
        "service": customer["service"],
        "status": customer["status"],
        "position": position,
        "estimated_wait": estimated_wait
    }

    connection.close()

    return token_data


# Customer tracking page
@app.route("/track/<token>")
def track_token(token):

    token_data = get_token_details(token)

    if token_data is None:
        return "Token not found", 404

    return render_template(
        "track.html",
        token_data=token_data
    )


# API for automatic tracking updates
@app.route("/api/track/<token>")
def track_api(token):

    token_data = get_token_details(token)

    if token_data is None:
        return jsonify({"error": "Token not found"}), 404

    return jsonify(token_data)


# Staff dashboard
@app.route("/staff")
@login_required
def staff_dashboard():

    queues = {}

    for service in service_prefixes:
        queues[service] = get_service_queue(service)

    return render_template(
        "staff.html",
        queues=queues
    )


# Call next customer
@app.route("/call-next/<service>", methods=["POST"])
@login_required
def call_next(service):

    if service not in service_prefixes:
        return "Invalid service", 404

    connection = get_connection()

    serving = connection.execute(
        """
        SELECT COUNT(*) FROM queue
        WHERE service = ? AND status = 'Serving'
        """,
        (service,)
    ).fetchone()[0]

    if serving == 0:

        next_customer = connection.execute(
            """
            SELECT id FROM queue
            WHERE service = ? AND status = 'Waiting'
            ORDER BY id ASC
            LIMIT 1
            """,
            (service,)
        ).fetchone()

        if next_customer:

            connection.execute(
                """
                UPDATE queue
                SET status = 'Serving'
                WHERE id = ?
                """,
                (next_customer["id"],)
            )

    connection.commit()
    connection.close()

    return redirect(url_for("staff_dashboard"))


# Complete customer
@app.route("/complete/<service>/<token>", methods=["POST"])
@login_required
def complete_customer(service, token):

    if service not in service_prefixes:
        return "Invalid service", 404

    connection = get_connection()

    connection.execute(
        """
        UPDATE queue
        SET status = 'Completed'
        WHERE service = ?
        AND token = ?
        AND status = 'Serving'
        """,
        (service, token)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("staff_dashboard"))


# Run application
if __name__ == "__main__":
    app.run(debug=True)