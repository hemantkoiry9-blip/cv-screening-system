# ⚡ RecruitIQ – Automated CV Screening System

A web application that helps recruiters shortlist candidates efficiently by automatically screening resumes against job descriptions and ranking them by relevance score.

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-2.3+-black?style=flat-square&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-embedded-blue?style=flat-square&logo=sqlite)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## ✨ Features

- **Job Posting Management** — Create, view, and delete job postings with title, description, required skills, and preferred skills.
- **Bulk Resume Upload** — Upload multiple PDF, DOCX, or TXT resumes at once via drag-and-drop.
- **Automated Screening** — Keyword extraction and relevance scoring algorithm ranks resumes by match percentage.
- **Skill Gap Analysis** — Shows matched and missing skills for each candidate.
- **Visual Results** — Clean UI with score bars, color-coded badges, and sortable rankings.
- **Persistent Storage** — SQLite database stores all jobs, candidates, and screening history.
- **Responsive Design** — Works on desktop and mobile.

---

## 🏗️ Project Structure

```
cv-screening-system/
├── app.py                  # Flask routes and application entry point
├── requirements.txt        # Python dependencies
├── cv_screening.db         # SQLite database (auto-created on first run)
├── utils/
│   ├── __init__.py
│   ├── database.py         # DB init, CRUD helpers
│   └── screening.py        # CV parsing, scoring, and recommendation logic
├── templates/
│   ├── base.html           # Shared layout
│   ├── index.html          # Dashboard
│   ├── jobs.html           # Job listing
│   ├── new_job.html        # Create job form
│   └── job_detail.html     # Job + upload + screening results
└── static/
    ├── css/style.css       # Main stylesheet
    ├── js/main.js          # Client-side JS
    └── uploads/            # Uploaded resume files (auto-created)
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/cv-screening-system.git
cd cv-screening-system

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🔧 How the Scoring Works

Each resume is scored on three dimensions:

| Factor | Weight | Description |
|---|---|---|
| Skill Match | 50% | How many required/preferred skills are present |
| Keyword Overlap | 35% | Shared vocabulary between resume and job description |
| Experience | 15% | Years of experience detected in the resume |

**Score Bands:**

| Score | Label | Color |
|---|---|---|
| 80–100% | Strong Match | Green |
| 60–79% | Good Match | Blue |
| 40–59% | Partial Match | Yellow |
| 0–39% | Weak Match | Red |

---

## 📦 Switching to MySQL

The app ships with SQLite for zero-config setup. To use MySQL:

1. Install `pymysql`: `pip install pymysql`
2. In `utils/database.py`, replace:
   ```python
   conn = sqlite3.connect(DB_PATH)
   ```
   with:
   ```python
   import pymysql
   conn = pymysql.connect(host='localhost', user='root', password='pass', database='cv_screening')
   ```
3. Adjust `CREATE TABLE` syntax if needed (remove `AUTOINCREMENT` → `AUTO_INCREMENT`).

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite (MySQL-ready) |
| Frontend | HTML5, CSS3, Vanilla JS |
| PDF Parsing | PyPDF2 |
| DOCX Parsing | python-docx |
| Fonts | Google Fonts (DM Serif Display + DM Sans) |

---

## 📸 Screenshots

| Dashboard | Job Detail + Screening |
|---|---|
| _(run locally to view)_ | _(run locally to view)_ |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👤 Author

Built as a portfolio project demonstrating automated NLP-based resume screening.
