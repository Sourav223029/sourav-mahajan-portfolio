# Sourav Mahajan — Data Analyst Portfolio

Full-stack Data Analyst portfolio built with **Python (Flask)**, **HTML/CSS/JS**, and **MongoDB Atlas**, ready for **GitHub** and **Render** deployment.

## Features
- **Resume-Driven Showcase:** Highlights Sourav Mahajan's summary, technical skills (`Python`, `SQL`, `MySQL`, `Pandas`, `NumPy`, `Matplotlib`, `Excel`, `Power BI`, `Tableau`, `Git`, `GitHub`), analytics projects, and education.
- **Interactive Filtering & Modal Case Studies:** Filter skills by category, filter projects by tool, switch between Dark & Light themes, and open full project breakdowns.
- **MongoDB Integration:**
  - `GET /api/health` — Checks live MongoDB Atlas connectivity.
  - `GET /api/projects` — Fetches projects from MongoDB (`projects` collection) and auto-seeds resume projects on first connection.
  - `POST /api/contact` — Validates and stores recruiter/visitor contact inquiries in MongoDB (`messages` collection).
  - `POST /api/projects` — Optional admin endpoint (secured by `X-Admin-Key`) to add new projects to MongoDB.

---

## 1. Connect MongoDB Atlas (Free Tier)

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) and sign in / create a free account.
2. Create a **Free (M0)** cluster (any nearby region like Mumbai `ap-south-1`).
3. Under **Security → Database Access**, click **Add New Database User**:
   - Choose **Password** authentication.
   - Create a username (e.g., `portfolio_user`) and a strong password (avoid special characters like `@`, `:`, `/` or URL-encode them).
   - Give the role **Read and write to any database** (or `readWrite` on `portfolio_db`).
4. Under **Security → Network Access**, click **Add IP Address**:
   - Click **Allow Access from Anywhere** (`0.0.0.0/0`) so Render's dynamic servers can connect, then click **Confirm**.
5. Go to **Deployment → Database → Connect → Drivers** (Python `3.12` or later):
   - Copy the connection string, which looks like:
     ```text
     mongodb+srv://portfolio_user:<db_password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
     ```
   - Replace `<db_password>` with your database user password.

---

## 2. Run Locally

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# On Windows PowerShell:
.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
copy .env.example .env
# Edit .env and paste your real MONGO_URI

# 4. Run the Flask server
python app.py
```

Open `http://localhost:5000` in your browser.

---

## 3. Push Your Portfolio to GitHub

1. Install [Git](https://git-scm.com/downloads) if not already installed.
2. Create a new empty repository on [GitHub](https://github.com/new) (e.g., `sourav-mahajan-portfolio`) without a README/license.
3. Run these commands inside the project folder:

```bash
git init
git add .
git commit -m "Initial Data Analyst portfolio with Flask and MongoDB"
git branch -M main
git remote add origin https://github.com/<your-github-username>/sourav-mahajan-portfolio.git
git push -u origin main
```

> **Security check:** `.gitignore` already excludes `.env`, so your `MONGO_URI` password will **not** be uploaded to GitHub.

---

## 4. Deploy on Render

1. Go to [Render](https://render.com) and sign in with your **GitHub** account.
2. Click **New + → Web Service** and select your `sourav-mahajan-portfolio` repository.
3. Configure the service (or use the included `render.yaml` Blueprint):
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Instance Type:** `Free`
4. Scroll to **Environment Variables** and add:
   - `MONGO_URI` = `your MongoDB Atlas connection string`
   - `MONGO_DB_NAME` = `portfolio_db`
   - `ADMIN_KEY` = `any-strong-random-secret`
5. Click **Create Web Service**.
6. Wait for the build to finish, then open your Render URL (`https://sourav-mahajan-portfolio.onrender.com`):
   - Visit `/api/health` → should show `{"mongodb": "connected", "status": "ok"}`.
   - Submit the Contact Form → check your MongoDB Atlas **Browse Collections → `portfolio_db.messages`** to see your saved message!
