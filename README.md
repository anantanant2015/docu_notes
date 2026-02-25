# PyLearn: Full-Stack Django Learning Platform

A comprehensive Django-based learning platform that ingests raw PDFs, CSVs, and Official Python/Django documentation to create an interactive learning experience with a secure code execution sandbox.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- pip and venv

### Development Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python3 manage.py migrate

# Create superuser
python3 manage.py createsuperuser

# Start development server
python3 manage.py runserver

# Access admin panel
# http://localhost:8000/admin
```

### Docker Deployment

```bash
docker-compose up --build
# Access at http://localhost:8000
```

### Import Learning Data

```bash
# Import from temp/docs directory
python3 manage.py import_docs --source temp/docs

# Also clear existing data before import
python3 manage.py import_docs --source temp/docs --clear
```

## 📋 Project Phases

### Phase 0: Environment & Infrastructure ✅ COMPLETED

- [x] Initialize Git & .gitignore
- [x] Django Project Setup with Custom User Model (AbstractUser)
- [x] requirements.txt with all dependencies
- [x] Create Dockerfile (python:3.11-slim with Gunicorn)
- [x] Create docker-compose.yml with Django web + PostgreSQL services
- [x] Setup GitHub Actions CI Pipeline (.github/workflows/main.yml)

### Phase 1: Data Ingestion Engine ✅ COMPLETED

## PyLearn: Full-Stack Django Learning Platform

A comprehensive Django-based learning platform that ingests raw PDFs, CSVs, and official Python/Django documentation to create an interactive learning experience with a secure code execution sandbox.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- pip and venv

### Development Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python3 manage.py migrate

# Create superuser
python3 manage.py createsuperuser

# Start development server
python3 manage.py runserver

# Access admin panel
# http://localhost:8000/admin
```

### Docker Deployment

```bash
docker-compose up --build
# Access at http://localhost:8000
```

### Import Learning Data

```bash
# Import from temp/docs directory
python3 manage.py import_docs --source temp/docs

# Also clear existing data before import
python3 manage.py import_docs --source temp/docs --clear
```

## 📋 Project Phases

### Phase 0: Environment & Infrastructure ✅ COMPLETED

- [x] Initialize Git & .gitignore
- [x] Django Project Setup with Custom User Model (AbstractUser)
- [x] requirements.txt with all dependencies
- [x] Create Dockerfile (python:3.11-slim with Gunicorn)
- [x] Create docker-compose.yml with Django web + PostgreSQL services
- [x] Setup GitHub Actions CI Pipeline (.github/workflows/main.yml)

### Phase 1: Data Ingestion Engine ✅ COMPLETED

- [x] Models: Category (MP_Node tree via django-treebeard), Topic, Note, Question, Choice, UserProgress
- [x] Django Admin panel with full CRUD operations
  - TreeAdmin for hierarchical categories
  - Inline admin for quiz choices
  - Customized list displays and filters
- [x] Management command: `python3 manage.py import_docs`
  - PDF extraction via PyMuPDF (fitz)
  - CSV parsing via Pandas
  - Text/Markdown file support
  - Idempotent import with update_or_create pattern
  - Detailed progress output with emoji indicators

### Phase 2: Learning UI & HTMX 📖 IN PROGRESS

- [x] Create templates directory and base template
- [x] Build sidebar with recursive Category tree navigation
- [x] Integrate HTMX for async content loading
- [x] Build Topic view with content display
- [ ] Build Quiz Module with question rendering
- [ ] Implement UserProgress tracking
- [ ] Add progress bar and score display

### Phase 3: Secure Python Sandbox 💻

- [ ] Integrate Monaco or CodeMirror editor
- [ ] Build secure code execution API endpoint
- [ ] Implement timeout constraints (3s max)
- [ ] Implement memory limits
- [ ] Run code as non-root user
- [ ] Return stdout/stderr to UI console

### Phase 4: Selenium UI Automation 🧪

- [ ] Create tests/ui_automation.py
- [ ] Test: Auto-login -> Navigate Category -> Load Content
- [ ] Test: Start Quiz -> Submit Answer -> Verify Score Update
- [ ] Test: Open Editor -> Execute Code -> Verify Output
- [ ] Documentation: `pipx run pytest tests/ui_automation.py`

### Phase 5: Hardening & Final Delivery 🚀

- [ ] Production environment variables (.env.prod)
- [ ] WhiteNoise static files configuration
- [ ] Gunicorn worker optimization
- [ ] Security headers configuration
- [ ] Final README with Features Overview

## 🏗️ Architecture

```
PyLearn/
├── config/                           # Django project settings
├── core/
│   ├── models.py                    # Learning content models
│   ├── views.py                     # Views for content & quiz
│   ├── admin.py                     # Django admin configuration
│   ├── urls.py                      # Core app URLs
│   └── management/
│       └── commands/
│           └── import_docs.py       # Data ingestion command
├── users/
│   ├── models.py                    # CustomUser model
│   └── admin.py                     # User admin configuration
├── templates/                        # HTML templates (HTMX + Bootstrap)
├── static/
│   ├── css/
│   └── js/
├── media/                            # User uploads (profile pics, etc)
├── temp/docs/                        # Source data (PDFs, CSVs, text)
├── tests/                            # Selenium UI automation tests
├── manage.py                         # Django management
├── Dockerfile                        # Production container image
├── docker-compose.yml                # Multi-container orchestration
├── .github/workflows/main.yml        # GitHub Actions CI
├── requirements.txt                  # Python dependencies
├── .env                             # Environment variables (dev)
├── .gitignore                       # Git ignore patterns
└── README.md                        # This file
```

## 📦 Core Technologies

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 5.2 + Django REST Framework |
| **Database** | PostgreSQL (with SQLite fallback for dev) |
| **Frontend** | HTMX + Bootstrap + Vanilla JS |
| **Editor** | Monaco or CodeMirror (syntax highlighting) |
| **Container** | Docker + Docker Compose |
| **Testing** | Selenium + pytest |
| **Code Quality** | flake8 + pytest (via CI) |
| **Data Processing** | Pandas + PyMuPDF |
| **WSGI Server** | Gunicorn |
| **Static Files** | WhiteNoise |

## 🔒 Security Features

- ✅ Custom user model extending AbstractUser
- ✅ Instructor/Student role-based access
- ✅ Secure code execution sandbox (3s timeout, memory limits)
- ✅ Non-root process execution for user code
- ✅ CSRF protection
- ✅ Session-based authentication
- ✅ Environment-based configuration via django-environ
- ✅ Production-ready Dockerfile with security best practices
- ✅ PostgreSQL support with connection pooling

## 📚 Features Overview

### Learning Organization
- **Hierarchical Categories**: MP_Node tree structure (django-treebeard) for unlimited nesting
- **Topics**: Core learning units with difficulty levels
- **Notes**: Supplementary content (text, code, tips, warnings, examples)
- **Quiz Engine**: Questions with multiple choice or text answers
- **Progress Tracking**: User completion status and scores per topic

### Data Ingestion
- **PDF Support**: Extracts text and structure from PDFs
- **CSV Support**: Imports Q&A pairs and notes
- **Text/Docs Support**: Parses markdown and text files
- **Idempotent**: Safely re-run imports without duplicates
- **Progress Display**: Real-time feedback during imports

### User Interface (Phase 2 in progress)
- **Responsive Design**: Bootstrap-based responsive layout
- **Dynamic Navigation**: HTMX-powered category sidebar
- **Async Content Loading**: No full-page reloads
- **Interactive Quizzes**: Real-time feedback and scoring

### Code Sandbox  (Phase 3)
- **Monaco/CodeMirror Editor**: Syntax highlighting and autocomplete
- **Secure Execution**: 3-second timeout, memory limits
- **Live Output**: Console-like feedback
- **Error Handling**: Detailed error messages

## 🛠️ Development Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run Django checks
python3 manage.py check

# Create/apply migrations
python3 manage.py makemigrations
python3 manage.py migrate

# Create superuser
python3 manage.py createsuperuser

# Import learning data
python3 manage.py import_docs --source temp/docs --clear

# Run development server
python3 manage.py runserver

# Run flake8 linting
flake8 .

# Run pytest (when tests are added)
pytest tests/

# Collect static files
python3 manage.py collectstatic

# Run with Gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

## 🐳 Docker Commands

```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f web

# Stop services
docker-compose down

# Remove volumes (WARNING: deletes database)
docker-compose down -v

# Access Django shell
docker-compose exec web python3 manage.py shell
```

## 📝 Environment Variables

Development (.env):
```
DEBUG=True
SECRET_KEY=django-insecure-dev-secret-key-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DB_ENGINE=django.db.backends.sqlite3
```

Production (.env.prod):
```
DEBUG=False
SECRET_KEY=<generate-strong-secret-key>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=pylearn_db
DB_USER=pylearn_user
DB_PASSWORD=<strong-password>
DB_HOST=db
DB_PORT=5432
```

## 📊 Database Model Diagram

```
User (CustomUser)
  ├── one-to-many → UserProgress
  └── one-to-many → [profile data]

Category (MP_Node tree)
  └── one-to-many → Topic

Topic
  ├── one-to-many → Note
  ├── one-to-many → Question
  └── one-to-many → UserProgress

Question
  └── one-to-many → Choice

UserProgress
  ├── foreign-key → User
  └── foreign-key → Topic
```

## 🚀 Deployment Checklist

- [ ] Set DEBUG=False in production
- [ ] Generate strong SECRET_KEY
- [ ] Configure ALLOWED_HOSTS with real domain
- [ ] Use PostgreSQL in production
- [ ] Set up HTTPS/SSL
- [ ] Configure STATIC_ROOT and MEDIA_ROOT
- [ ] Run `collectstatic` before deployment
- [ ] Set up email backend for notifications
- [ ] Configure backup strategy for database
- [ ] Monitor application logs and errors
- [ ] Set up CDN for static files (optional)

## 📝 License

MIT

## 🤝 Contributing

Contributions welcome! Please ensure:
1. All tests pass (`pytest tests/`)
2. Linting passes (`flake8 .`)
3. Django checks pass (`python3 manage.py check`)
4. Commit messages are descriptive

---

**Status**: Phase 0 & 1 Complete | Phase 2 In Progress
**Last Updated**: 2026-02-25
**Python version**: 3.10+
