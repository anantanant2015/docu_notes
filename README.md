# PyLearn: Full-Stack Django Learning Platform

A comprehensive Django-based learning platform that ingests raw PDFs, CSVs, and Official Python/Django documentation to create an interactive learning experience with a secure code execution sandbox.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- pipx (for virtual environment management and tool execution)

### Setup

```bash
# Create virtual environment using Python 3
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run initial setup
python3 manage.py migrate
python3 manage.py createsuperuser

# Start development server
python3 manage.py runserver
```

### Docker Deployment

```bash
docker-compose up --build
```

## 📋 Project Phases

### Phase 0: Environment & Infrastructure ✅

- [x] Initialize Git & .gitignore
- [x] Django Skeleton & Custom User Model
- [x] Requirements.txt with all dependencies
- [ ] Create Dockerfile
- [ ] Create docker-compose.yml (Django + PostgreSQL)
- [ ] Setup GitHub Actions CI Pipeline

### Phase 1: Data Ingestion Engine 📂

- [ ] Admin panel registration for all models
- [ ] Build management/commands/import_docs.py
- [ ] Implement PDF extraction (PyMuPDF)
- [ ] Implement CSV parsing (Pandas)
- [ ] Parse Official Python/Django Docs
- [ ] Ensure idempotent import (update_or_create)

### Phase 2: Learning UI & HTMX 📖

- [ ] Base templates with Bootstrap
- [ ] Dynamic sidebar with Category tree navigation
- [ ] Integrate HTMX for async content loading
- [ ] Build Quiz Module with result tracking
- [ ] Implement UserProgress tracking

### Phase 3: Secure Python Sandbox 💻

- [ ] Integrate Monaco or CodeMirror editor
- [ ] Build secure code execution API endpoint
- [ ] Implement timeout & memory constraints
- [ ] Run code as non-root user
- [ ] Return stdout/stderr to UI

### Phase 4: Selenium UI Automation 🧪

- [ ] Create tests/ui_automation.py
- [ ] Test: Auto-login -> Navigate Category -> Load Content
- [ ] Test: Start Quiz -> Submit Answer -> Verify Score
- [ ] Test: Open Editor -> Execute Code -> Verify Output
- [ ] Document: `pipx run pytest tests/ui_automation.py`

### Phase 5: Hardening & Final Delivery 🚀

- [ ] Configure WhiteNoise for static files
- [ ] Setup Gunicorn as WSGI server
- [ ] Prepare production .env configuration
- [ ] Final README with "Features Overview"

## 🏗️ Architecture

```
PyLearn/
├── config/               # Django project settings
├── core/                 # Learning content models & views
├── users/                # Custom User model & auth
├── templates/            # HTML templates with HTMX
├── static/               # CSS, JS, favicon
├── media/                # User uploads
├── temp/docs/            # Source data (PDFs, CSVs, DOCs)
├── tests/                # Selenium UI automation tests
├── manage.py             # Django CLI
├── Dockerfile            # Container image
├── docker-compose.yml    # Multi-container orchestration
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## 📦 Core Technologies

- **Backend**: Django 5.2+ with DRF
- **Database**: PostgreSQL (with SQLite fallback for dev)
- **Frontend**: HTMX + Vanilla JS (Monaco/CodeMirror)
- **Containerization**: Docker & Docker Compose
- **Testing**: Selenium, pytest
- **Code Quality**: flake8, pytest via pipx
- **Data Processing**: Pandas (CSV), PyMuPDF (PDF)

## 🔒 Security Features

- Custom user model with instructor/student roles
- Secure code execution sandbox (3s timeout, memory limits)
- Non-root process execution for user code
- CSRF protection
- Session-based authentication

## 📚 Features

- **Hierarchical Learning**: MPPT-based category tree
- **Multi-Format Ingestion**: PDFs, CSVs, Official Docs
- **Interactive Quizzes**: Real-time progress tracking
- **Code Editor**: Built-in Python sandbox with live execution
- **HTMX Integration**: Fast, async UI without page reloads
- **UI Automation**: Comprehensive Selenium test suite

## 🛠️ Development

Run linting and tests:
```bash
source venv/bin/activate
pipx run flake8 .
pipx run pytest tests/ui_automation.py
```

Check Django health:
```bash
python3 manage.py check
```

Import learning data:
```bash
python3 manage.py import_docs --source temp/docs --clear
```

## 📝 License

MIT
