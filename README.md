# ResumeX Tracker

#### Video Demo: https://youtu.be/vwgfWWMePPg

#### Description:

ResumeX Tracker is a web application that solves a real problem I face every day as a Global Recruiter: keeping track of job applications alongside the AI-powered match scores from ResumeX, my resume analysis tool. Before building this app, all application data lived in browser localStorage — it would disappear if you cleared your browser, couldn't be accessed from another device, and had no real user accounts. ResumeX Tracker replaces that with a proper server-side database, user authentication, and a clean dashboard.

## Background and Motivation

I built ResumeX (a Next.js + OpenAI application) earlier in 2026 as a tool to help job seekers analyze how well their resume matches a job description. The tool gives a match score (0-100), identifies missing keywords, and suggests improvements. The natural next step was a way to track all those applications and their scores in one place. This CS50x final project is exactly that companion tool.

## What the Application Does

ResumeX Tracker lets any job seeker create an account, log in, and manage their entire job search pipeline. Here is what each part of the app does:

**Dashboard (`/`):** The main page shows a stats bar at the top with five counters — Total, Applied, Interview, Offer, and Rejected — that update in real time as you change application statuses. Below the stats is a filterable table listing every application with company name, role, status badge (color-coded), a visual match score progress bar, and the date added. A live JavaScript filter lets you type any keyword to instantly narrow the table without a page reload.

**Add Application (`/add`):** A form where you enter the company name, role/title, an optional job posting URL, the current status (Applied, Interview, Offer, Rejected, or Saved), the ResumeX match score (0-100) from running the resume analyzer, and any notes such as recruiter contact info or interview prep reminders. Both company and role are required; everything else is optional.

**Application Detail (`/application/<id>`):** Clicking "View" on any row opens the detail page, which is a pre-filled edit form. You can update any field and save changes. If a job URL was saved, a "View Job Post" button opens the original posting in a new tab. A Danger Zone card at the bottom lets you delete the application, with a JavaScript confirmation dialog to prevent accidental deletes.

**Authentication (`/register`, `/login`, `/logout`):** Users register with a username and password. Passwords are hashed using Werkzeug's `generate_password_hash` before being stored — plain-text passwords are never saved to the database. On login, `check_password_hash` verifies the credential. Sessions are managed with Flask-Session using filesystem storage, and the `login_required` decorator protects all routes that require authentication.

## Files

- **`app.py`** — The Flask application. Contains all seven routes: index, register, login, logout, add, detail, and delete. Implements server-side validation for all form inputs, including checking that match scores are integers between 0 and 100, and that required fields are not empty. Uses the CS50 SQL library for all database queries with parameterized `?` placeholders to prevent SQL injection.

- **`schema.sql`** — Defines the two database tables. The `users` table stores usernames and password hashes. The `applications` table stores all job application data with a foreign key linking each application to its owner user. The `created_at` column uses `DEFAULT CURRENT_TIMESTAMP` so dates are recorded automatically.

- **`templates/layout.html`** — The base Jinja2 template extended by all other pages. Includes the Bootstrap 5 CDN, the custom stylesheet, a responsive navbar (with conditional links based on login state), flash message display, and a footer.

- **`templates/index.html`** — The dashboard template. Loops over the applications list to build the stats counters dynamically in Python and renders a table with status badges and progress bars. Includes a `<script>` block with a `filterInput` event listener that hides non-matching rows client-side.

- **`templates/add.html`** — The add application form. Uses Bootstrap grid to place status and match score side by side on larger screens.

- **`templates/detail.html`** — The edit/view form for a single application. Pre-fills all fields from the existing database record. Includes the delete form with a `confirm()` call in `onsubmit`.

- **`templates/login.html`** and **`templates/register.html`** — Simple centered card forms for authentication.

- **`static/styles.css`** — Custom CSS that adds color to the stat cards (blue for Applied, orange for Interview, green for Offer, red for Rejected), styles the status badges to match, and adds a subtle top border to the footer.

## Design Decisions

One decision I thought carefully about was where to put the `login_required` decorator. In the CS50 Finance problem set, it is imported from `helpers.py`. In this project I implemented it directly in `app.py` using `functools.wraps`, which keeps the project self-contained with fewer files — an intentional choice since this is a standalone tool, not a framework meant to be reused.

I also considered using a separate `status_history` table to track when each status changed, which would enable a timeline view per application. I decided against it to keep the scope focused — the app already solves the core problem, and a history table would require additional routes, templates, and queries that go beyond what this project needs to demonstrate.

The match score field is optional rather than required. This makes the app useful even without running ResumeX — you can track applications you submitted manually before ever analyzing the resume. When no score exists, the dashboard shows a dash instead of a progress bar.

## How It Connects to ResumeX

The match score field is designed to hold the exact percentage that the ResumeX Analyzer returns after comparing a resume to a job description. The workflow is: run your resume through the ResumeX Analyzer at resume-x-rose.vercel.app, note the match score, then come to ResumeX Tracker and log the application with that score. The color thresholds on the progress bar (green above 70, orange 40-69, red below 40) mirror the concern levels in the ResumeX analysis output.

## Technologies Used

Python, Flask, SQLite via the CS50 SQL library, Jinja2 templating, Bootstrap 5, JavaScript (for the live filter and delete confirmation), and Werkzeug for password hashing. All skills introduced in CS50x 2026.