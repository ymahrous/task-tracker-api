# Task Tracker API & Frontend - Assignment 2

## Why PostgreSQL?
While SQLite is great for local development, real-world applications require databases that can handle multiple concurrent users, scale vertically, and persist data reliably in the cloud. PostgreSQL is a robust, open-source relational database that provides these enterprise-level features, making it the standard choice for production backends.

## Project Architecture
This project is separated into three distinct layers:
1. **Database (PostgreSQL):** Stores our data permanently in the cloud.
2. **Backend (FastAPI):** Serves the API endpoints at `http://localhost:8000`. It talks to the database using SQLAlchemy.
3. **Frontend (Streamlit):** Provides a visual UI at `http://localhost:8501`. It talks to the Backend using HTTP requests.

The client (Streamlit) never talks to the database directly; it only communicates with the API. This separation of concerns is a core backend engineering principle.

## Environment Setup (`.env`)
This project requires a `.env` file in the root directory to store environment variables securely. **Never commit your `.env` file to GitHub!**

Create a `.env` file and add the following variables:

```env
# The connection string to your PostgreSQL database
DATABASE_URL=postgresql://username:password@host:port/database_name

# The URL where the FastAPI backend is running (used by the Streamlit frontend)
API_URL=http://localhost:8000
```
*Note: If you are using a cloud provider like Supabase or Neon, you can find the `DATABASE_URL` in your database dashboard settings.*

## How to Start the Project

### Prerequisites
- Python 3.8+
- A running PostgreSQL database (local or cloud)

### 1. Setup Environment
Run the following command to create the virtual environment and install all dependencies (FastAPI, SQLAlchemy, Streamlit, etc.):
```bash
make setup
```

### 2. Run the Backend (FastAPI)
Open a terminal and start the API server. It will automatically create the `tasks` table and seed 3 example tasks if the database is empty.
```bash
make run-backend
```
*The API will be available at `http://localhost:8000`*

### 3. Run the Frontend (Streamlit)
Open a **separate, new terminal window** (keep the backend running in the first one) and start the UI:
```bash
make run-frontend
```
*A browser window will automatically open at `http://localhost:8501` where you can visually interact with your tasks.*

## API Endpoints
The API exposes the following CRUD endpoints:

| Method   | Endpoint       | Description                  |
|----------|----------------|------------------------------|
| `GET`    | `/tasks`       | Get all tasks (supports `?search=` and `?done=true` filters) |
| `GET`    | `/tasks/{id}`  | Get a specific task by ID    |
| `POST`   | `/tasks`       | Create a new task            |
| `PUT`    | `/tasks/{id}`  | Update an existing task      |
| `DELETE` | `/tasks/{id}`  | Delete a task                |

## Database Screenshot
<img src="public/frontend.png" alt="Task Tracker Frontend UI" width="600">