# SkillSync AI

SkillSync AI is a Django full-stack prototype for an AI-powered career readiness and hiring platform. It maps the DOCX requirements into working modules for students, mentors/professionals, and recruiters.

## Features

- Student dashboard for career readiness metrics.
- Skill-building modules for aptitude, coding, communication, resume, and interview readiness.
- AI-style mock interview evaluator with practical scoring and feedback.
- Resume analysis against company-specific requirements.
- Mentorship and referral request workflow with professional mentors.
- Recruiter dashboard that ranks candidates by performance metrics.
- Demo seed command for quick testing.

## Project Structure

```text
Skill Sync Project/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
├── skillsync_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── career/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   └── management/
│       └── commands/
│           └── seed_demo.py
├── templates/
│   ├── base.html
│   └── career/
│       ├── dashboard.html
│       ├── interview.html
│       ├── mentors.html
│       ├── recruiter_dashboard.html
│       ├── resume_analysis.html
│       └── skill_modules.html
└── static/
    └── css/
        └── styles.css
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

If you use the Codex-bundled runtime for quick verification, dependencies can also be installed into `.deps`; otherwise a normal virtual environment is cleaner.

Demo users created by `seed_demo`:

- `student_demo` / `skillsync123`
- `mentor_demo` / `skillsync123`
- `recruiter_demo` / `skillsync123`

!Thank you for reviewing my code.
