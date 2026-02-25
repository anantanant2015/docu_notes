# PyLearn: A Django-based Learning Platform

This project is an autonomous build of a full-stack Django-based learning platform.

## ⚠️ REQUIRED SETUP: Virtual Environment

All project dependencies must use a Python virtual environment exclusively.

### Setup Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Always activate the virtual environment before working:**
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## Project Phases

### Phase 0: Environment & Infrastructure (The Foundation)

- [x] Initialize Git
- [x] Create .gitignore
- [x] Install dependencies
- [ ] Initialize Django with a Custom User Model
- [ ] Create Dockerfile
- [ ] Create docker-compose.yml
- [ ] Setup CI Pipeline with GitHub Actions

### Phase 1: Data Ingestion Engine (The Core)

- [ ] Model Category, Topic, Note, Question/Choice
- [ ] Build 'import_docs' management command
- [ ] Implement PDF, CSV, and Docs logic
- [ ] Ensure the script is idempotent

### Phase 2: Learning UI & HTMX (The Experience)

- [ ] Build dynamic navigation sidebar
- [ ] Integrate HTMX for content swapping
- [ ] Build Quiz Module
- [ ] Implement quiz submission and result tracking

### Phase 3: Secure Python Sandbox (The Editor)

- [ ] Integrate Monaco Editor or CodeMirror
- [ ] Build secure code execution API endpoint
- [ ] Implement security constraints (timeout, memory, user)
- [ ] Return stdout/stderr to the UI

### Phase 4: Selenium UI Automation (The Validator)

- [ ] Create tests/ui_automation.py
- [ ] Script login and content verification test
- [ ] Script quiz submission and score verification test
- [ ] Script code editor execution test
- [ ] Document how to run UI automation tests

### Phase 5: Hardening & Final Delivery

- [ ] Configure WhiteNoise for static files
- [ ] Set up Gunicorn as the WSGI server
- [ ] Prepare production .env configuration
- [ ] Update README.md with "How to Start" and "Features Overview"
