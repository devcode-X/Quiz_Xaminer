# QuizXaminer

QuizXaminer is a multiuser web application and API designed as an exam preparation platform. Users engage with quiz content in a dynamic, interactive manner, and the system supports two primary roles:

- **Admin (Quiz Master):**  
  - Create, edit, and delete subjects, chapters, and quizzes (with multiple-choice questions).  
  - Manage user data, view summary charts (via Chart.js), and search for users, subjects, and quizzes.

- **User:**  
  - Register and log in to a personalized dashboard.  
  - View and attempt quizzes (with optional timers) and track performance with a history of recent scores.

This robust system facilitates efficient quiz management and interactive exam preparation, making it an ideal platform for scalable performance analysis.

---

## Features

- **Admin Dashboard:** CRUD for subjects, chapters, quizzes, and questions; search functionality; interactive summary charts.
- **User Dashboard:** Personalized view of available quizzes and the 5 most recent scores; dedicated quiz results with options to retake or return.
- **High Contrast Mode:** A global toggle for improved accessibility.

---

## Tech Stack

- **Flask:** Core web framework for routing and session management.
- **Jinja2:** Dynamic HTML templating.
- **Bootstrap 5:** Responsive front-end styling.
- **Flask-SQLAlchemy & sqlite3:** ORM layer and lightweight database.
- **Chart.js:** Generates interactive charts for dashboard insights.
  

---

## API Design (Key Endpoints)

1. **/login** – Combined login for admin and users.
2. **/register** – User registration.
3. **/admin/dashboard** – Admin dashboard with management features and chart data.
4. **/user/quiz_portal** – User dashboard showing available quizzes and recent scores.
5. **/user/quiz/start/<int:quiz_id>** – Start a quiz, calculate score, and display results.

*Optional:* An endpoint such as **/api/chart-data** could provide additional JSON data for Chart.js.

---

## Architecture

The root folder includes:  
`app.py` – Main application entry point,  
`website/` – Contains admin.py, user.py, auth.py, etc.,  
`instance/` – Contains the database file,  
`models/` – Contains database.py,  
`static/` – Holds CSS, images, and stats images,  
`templates/` – Contains all HTML templates,  
`create_db.py` – Script to create/update the database.

