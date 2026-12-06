# Student Grade Manager (Flask)

A simple Flask + SQLite app for managing students and their grades (Math, Science, English), with automatic average and letter-grade calculation. Built to be easy to run locally and deploy quickly.

## Features
- Add, edit, delete students
- Auto-calculated average and letter grade (A–F)
- Search by name or roll number
- SQLite database (zero config)
- Ready for deployment with `gunicorn` + `Procfile`

## Project structure
```
student_grade_app/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── Procfile             # For Heroku/Render style deployment
├── templates/           # HTML templates (Jinja2)
│   ├── base.html
│   ├── index.html
│   ├── add.html
│   └── edit.html
└── static/
    └── style.css         # Styling
```

## Run locally

1. **Create a virtual environment (recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate    # Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**
   ```bash
   python app.py
   ```
   The app runs on `http://localhost:5000` and creates `grades.db` automatically on first run.

## Deployment options

### Option A: Render.com (free tier, easiest)
1. Push this project to a GitHub repo.
2. On Render, create a new **Web Service** from your repo.
3. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Deploy. Render auto-detects the `PORT` env var, which `app.py` already reads.

### Option B: Heroku
```bash
heroku create your-app-name
git push heroku main
heroku open
```
The included `Procfile` handles the start command.

### Option C: Any VPS (e.g. DigitalOcean, EC2)
```bash
pip install -r requirements.txt
gunicorn --bind 0.0.0.0:8000 app:app
```
Put this behind Nginx or a reverse proxy for production use.

### Option D: PythonAnywhere
Upload the files, create a virtualenv, install `requirements.txt`, and point the WSGI config to `app.app`.

## Notes on the database
- By default, uses local SQLite (`grades.db`), created automatically — nothing to configure.
- For production, set the `DATABASE_URL` environment variable to a Postgres/MySQL URL (e.g. on Render/Heroku) and SQLAlchemy will use it instead:
  ```bash
  export DATABASE_URL=postgresql://user:pass@host:5432/dbname
  ```

## Environment variables (optional)
| Variable      | Purpose                          | Default             |
|---------------|-----------------------------------|----------------------|
| `SECRET_KEY`  | Flask session secret              | `dev-secret-key-change-me` |
| `DATABASE_URL`| Database connection string        | local SQLite file    |
| `PORT`        | Port to run on (used by hosts)    | `5000`               |

Change `SECRET_KEY` before deploying to production.
