# ResumeX Tracker

<p align="center">
  <strong>A focused Flask application for tracking a job-search pipeline and ResumeX match scores.</strong><br />
  Built as a CS50x 2026 final project with server-side accounts, SQLite persistence, status tracking, and a searchable dashboard.
</p>

<p align="center">
  <a href="https://youtu.be/vwgfWWMePPg"><strong>Watch the video demo</strong></a>
  ·
  <a href="#quickstart">Run locally</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-Flask-3776AB?logo=python&logoColor=white" alt="Python and Flask" />
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Project-CS50x_2026-A51C30" alt="CS50x 2026 final project" />
</p>

<p align="center">
  <a href="https://youtu.be/vwgfWWMePPg">
    <img src="./docs/video-preview.png" alt="ResumeX Tracker dashboard shown in the video demo" />
  </a>
</p>

## Features

- Register, sign in, and sign out with Werkzeug password hashing
- Add, edit, view, and delete job applications
- Track `Saved`, `Applied`, `Interview`, `Offer`, and `Rejected` states
- Store an optional job URL, ResumeX match score, notes, and creation date
- Filter the dashboard by company, role, or status without reloading the page
- Keep each user's records isolated in server-side queries

## Why it exists

ResumeX produces a role-to-resume match score and application context. This companion project moves the tracking step out of browser-only storage and into a small authenticated server application that can be studied independently.

## Quickstart

Prerequisites: Python 3.11+ and `pip`.

```bash
git clone https://github.com/VicenteBarrientos/resumex-tracker.git
cd resumex-tracker
python -m venv .venv
```

Activate the environment.

On macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and copy the environment template:

```bash
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, copy the environment template with:

```powershell
Copy-Item .env.example .env
```

Replace the placeholder `SECRET_KEY` in `.env` with a long random value before using the app in a shared or hosted environment. The app loads this file through `python-dotenv`.

Initialize a fresh local database and start Flask:

```bash
python scripts/init_db.py
flask --app app run --debug
```

Open <http://127.0.0.1:5000> and create a local account.

Alternatively, set the same variable through the hosting platform or shell environment:

```env
SECRET_KEY="replace-with-a-long-random-value"
```

If `SECRET_KEY` is absent, the app generates an ephemeral signing key suitable for local development. Because server-side session identifiers are signed, existing sessions become invalid after a restart.

## Project structure

```text
app.py                  Flask routes, authentication and validation
schema.sql              Users and applications tables
scripts/init_db.py      Local database initializer
templates/              Jinja2 pages
static/styles.css       Project styling
.env.example            Local environment template
requirements.txt        Python dependencies
```

## Data model

```mermaid
erDiagram
  USERS ||--o{ APPLICATIONS : owns
  USERS {
    integer id PK
    text username UK
    text hash
    datetime created_at
  }
  APPLICATIONS {
    integer id PK
    integer user_id FK
    text company
    text role
    text job_url
    text status
    integer match_score
    text notes
    datetime created_at
  }
```

## Security scope

This is an educational project, not a production authentication reference. Runtime databases, session files, virtual environments, and local secrets are ignored and must never be committed. A public deployment would also need CSRF protection, HTTPS-only cookies, production session storage, logging controls, backups, and a broader security review.

## ResumeX connection

The optional score field can store the result from the [ResumeX Analyzer](https://resumex.talentxrecruiting.com). The tracker also works without ResumeX; applications may be saved with no score.
