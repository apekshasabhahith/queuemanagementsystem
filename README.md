# QueueSmart – Smart Queue Management System

## About the Project

QueueSmart is a web-based queue management system designed to reduce physical waiting lines and improve customer flow in service centres.

Customers can generate tokens, select their required service, and track their queue position. Staff can manage customer queues through a dedicated dashboard.

## Features

### Customer Features
- Select from different service departments.
- Generate a unique queue token.
- View token number and queue position.
- Track queue status automatically.
- View estimated waiting time.

### Staff Features
- Secure staff login.
- Separate queues for each department.
- View serving, waiting, and completed customers.
- Call the next customer.
- Mark customers as completed.
- Automatic dashboard refresh.
- Staff logout.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| HTML | Webpage structure |
| CSS | User interface design |
| JavaScript | Automatic tracking updates |
| SQLite | Database |
| Jinja2 | Dynamic HTML rendering |

## Departments

1. General Consultation
2. Dental Consultation
3. Blood Testing

## Project Structure

QueueManagementSystem/
- app.py
- database.py
- queuesmart.db
- templates/
- static/
- .env
- .gitignore
- README.md

## Installation and Setup

### 1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

### 2. Open the project folder

cd QueueManagementSystem

### 3. Create a virtual environment

python -m venv venv

### 4. Activate the virtual environment

Windows:

venv\Scripts\activate

### 5. Install dependencies

pip install Flask python-dotenv

### 6. Configure environment variables

Create a `.env` file in the project root:

STAFF_USERNAME=admin
STAFF_PASSWORD=your_password
SECRET_KEY=your_secret_key

Use your own credentials and a strong random secret key.

### 7. Initialize the database

python database.py

### 8. Run the application

python app.py

### 9. Open in your browser

http://127.0.0.1:5000

## Staff Login

Open:

http://127.0.0.1:5000/staff-login

Use the credentials configured in your `.env` file.

## Future Enhancements

- Estimated waiting time based on actual service duration.
- SMS notifications when a customer's turn approaches.
- QR-code-based token tracking.
- Admin analytics and reports.
- WebSocket-based real-time updates.

## Project Status

Academic mini-project – Development version.