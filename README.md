# 📚 DocuNotes - Multi-User Document Management & Note-Taking System

A comprehensive Django-based platform for document management, note-taking, and AI-powered content analysis. Import documents in multiple formats (PDF, EPUB, DOCX, TXT, XLSX), organize them hierarchically, and create contextual notes with AI assistance.

## ✨ Key Features

### 🔐 Multi-User Support
- **User Authentication**: Full registration, login, and profile management
- **Personal Libraries**: Each user maintains their own document collections
- **Default Content**: System-wide default documents (pynotes, cs253) accessible to all users
- **Privacy**: User data isolation with row-level security

### 📄 Document Management
- **Multi-Format Support**: Import PDF, EPUB, DOCX, TXT, and XLSX files
- **Smart Parsing**: Automatic extraction of structure and content
- **Hierarchical Organization**: Categories and topics with unlimited nesting
- **My Imports & Default Imports**: Separate views for personal and system documents

### ✏️ Advanced Note-Taking
- **Contextual Notes**: Add notes to specific document sections
- **Rich Note Types**: Text, code snippets, tips, warnings, examples
- **Inline Display**: Notes appear directly below referenced content
- **User-Specific**: Each user's notes are private and organized

### 🤖 AI-Powered Features
- **Note Summarization**: AI-powered summaries of selected notes
- **Content Explanation**: Get AI explanations of complex concepts
- **Smart Search**: Semantic search across documents and notes
- **Q&A Generation**: Auto-generate quiz questions from content

### 💻 Code Execution Sandbox
- **Live Python Editor**: CodeMirror with syntax highlighting
- **Secure Execution**: Sandboxed environment with timeout and memory limits
- **Real-time Output**: Live stdout/stderr display with error handling

### 🎨 Modern UI/UX
- **Responsive Design**: Bootstrap 5 with mobile-first approach
- **HTMX Integration**: Dynamic content loading without page reloads
- **Three-Panel Layout**: Navigation | Content | Notes
- **Dark Mode Support**: Toggle between light and dark themes
- **Keyboard Shortcuts**: Enhanced productivity with hotkeys

## 🏗️ Architecture

```
DocuNotes/
├── config/                           # Django project settings
├── core/
│   ├── models.py                    # Document & content models
│   │   ├── Category (MP_Node tree)
│   │   ├── Topic
│   │   ├── Note
│   │   ├── Question & Choice
│   │   ├── DocumentCollection (NEW)
│   │   └── ImportedDocument (NEW)
│   ├── views.py                     # Views for content, quiz, import
│   ├── parsers.py (NEW)             # Document parsing (PDF, EPUB, DOCX, TXT)
│   ├── ai_service.py (NEW)          # AI integration (summarization, Q&A)
│   ├── admin.py                     # Django admin configuration
│   ├── urls.py                      # Core app URLs
│   └── management/
│       └── commands/
│           ├── import_docs.py       # Data ingestion command
│           └── load_defaults.py (NEW) # Load default documents
├── users/
│   ├── models.py                    # CustomUser model
│   ├── views.py (NEW)               # Auth views (login, register, profile)
│   ├── forms.py (NEW)               # User forms
│   └── admin.py                     # User admin configuration
├── templates/                        # HTML templates
│   ├── base.html                    # Base layout
│   ├── auth/ (NEW)                  # Login, register, profile
│   ├── core/
│   │   ├── index.html              # Main dashboard
│   │   ├── document_list.html (NEW)
│   │   ├── import.html (NEW)
│   │   └── partials/
│   │       ├── sidebar.html
│   │       ├── topic_detail.html
│   │       └── notes_panel.html (NEW)
├── static/
│   ├── css/
│   │   ├── main.css
│   │   └── dark-mode.css (NEW)
│   └── js/
│       ├── editor.js
│       ├── notes.js (NEW)
│       └── ai-features.js (NEW)
├── media/                            # User uploads
│   ├── documents/
│   └── profile_pictures/
├── temp/
│   ├── docs/                        # Source data for import
│   └── instructions/                # Development docs
├── tests/                            # Test suite
│   ├── test_parsers.py (NEW)
│   ├── test_auth.py (NEW)
│   └── ui_automation.py
├── manage.py                         # Django management
├── Dockerfile                        # Production container image
├── docker-compose.yml                # Multi-container orchestration
├── requirements.txt                  # Python dependencies
├── .env                             # Environment variables
└── README.md                        # This file
```

## 📦 Core Technologies

| Layer                     | Technology                                 |
| ------------------------- | ------------------------------------------ |
| **Backend**         | Django 5.2 + Django REST Framework         |
| **Database**        | PostgreSQL (with SQLite fallback for dev)  |
| **Frontend**        | HTMX + Bootstrap 5 + Vanilla JS            |
| **Editor**          | CodeMirror (syntax highlighting)           |
| **Document Parsing**| PyMuPDF, python-docx, ebooklib            |
| **AI Integration**  | OpenAI API / Anthropic (optional)          |
| **Background Tasks**| Celery + Redis                             |
| **Container**       | Docker + Docker Compose                    |
| **Testing**         | pytest + Selenium                          |
| **Code Quality**    | flake8 + black                             |
| **WSGI Server**     | Gunicorn                                   |
| **Static Files**    | WhiteNoise                                 |
| **Search**          | PostgreSQL Full-Text Search                |

## 🔒 Security Features

- ✅ Custom user model extending AbstractUser
- ✅ User authentication with registration & login
- ✅ Password reset and email verification
- ✅ User data isolation (row-level security)
- ✅ File upload validation and sanitization
- ✅ Secure code execution sandbox (3s timeout, memory limits)
- ✅ Non-root process execution for user code
- ✅ CSRF protection
- ✅ Session-based authentication
- ✅ Environment-based configuration via django-environ
- ✅ Production-ready Dockerfile with security best practices
- ✅ PostgreSQL support with connection pooling
- ✅ Rate limiting for AI and file uploads
- ✅ XSS and injection attack prevention

## 📚 Detailed Features

### 1. User Authentication & Authorization
- **Registration**: New users can create accounts with email verification
- **Login/Logout**: Secure session-based authentication
- **Password Management**: Reset and change password functionality
- **User Profiles**: Customizable profile with bio and picture
- **Roles**: Support for different user types (instructor/student)

### 2. Document Import & Management
- **Multi-Format Import**: 
  - **PDF**: Extract text and structure using PyMuPDF
  - **EPUB**: Parse chapters and content using ebooklib
  - **DOCX**: Extract formatted text using python-docx
  - **TXT**: Plain text import with structure detection
  - **XLSX**: Structured data import (existing)
- **Upload Interface**: Drag-and-drop file upload with progress bar
- **Document Collections**: Organize documents into collections
- **My Imports**: View and manage personally imported documents
- **Default Imports**: Access system-wide default content (pynotes, cs253)
- **Batch Operations**: Import multiple documents at once

### 3. Hierarchical Content Organization
- **Categories**: Unlimited nesting using MPTT (Modified Preorder Tree Traversal)
- **Topics**: Core content units with metadata
- **Sections**: Auto-detected sections from document structure
- **Navigation**: Intuitive breadcrumb and tree navigation
- **Search**: Find documents and topics quickly

### 4. Enhanced Note-Taking System
- **Contextual Notes**: Link notes to specific content sections
- **Note Types**:
  - 📝 Text notes
  - 💻 Code snippets with syntax highlighting
  - ⚠️ Warnings and important alerts
  - 💡 Tips and best practices
  - 📖 Examples and use cases
- **Inline Display**: Notes appear directly below referenced content
- **Rich Editor**: Markdown support with preview
- **Note Management**: Create, edit, delete, and organize notes
- **User-Specific**: Each user has private notes

### 5. AI-Powered Features 🤖
- **Note Summarization**: 
  - Select multiple notes and get AI-generated summary
  - Configurable summary length (short, medium, detailed)
  - Key points extraction
- **Content Explanation**:
  - Highlight text and ask AI to explain
  - Simplification for beginners
  - Deep dive for advanced users
- **Q&A Generation**:
  - Auto-generate quiz questions from content
  - Multiple choice and open-ended questions
  - Difficulty level customization
- **Smart Search**:
  - Semantic search understanding context
  - Related content suggestions
  - Search ranking by relevance

### 6. Interactive Code Sandbox
- **CodeMirror Editor**: Python syntax highlighting
- **Live Execution**: Run code with Ctrl+Enter or button click
- **Secure Sandbox**: Resource limits (3s timeout, 256MB memory)
- **Output Console**: Real-time stdout/stderr with color coding
- **Error Handling**: Detailed error messages and stack traces
- **Code Snippets**: Save and reuse code snippets

### 7. Quiz & Assessment System
- **Question Bank**: Store questions linked to topics
- **Multiple Choice**: Auto-graded multiple choice questions
- **Text Answers**: Open-ended questions with manual grading
- **Progress Tracking**: Track user scores and completion
- **Instant Feedback**: See results immediately after submission

### 8. User Progress & Analytics
- **Completion Tracking**: Track which topics are completed
- **Score Dashboard**: View quiz scores and performance
- **Learning Streaks**: Encourage consistent learning
- **Activity History**: See recent documents and notes
- **Statistics**: Personal learning analytics

## � Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL (or SQLite for development)
- Redis (for Celery background tasks)
- Git

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd python-django-notes

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load default documents (pynotes, cs253)
python manage.py load_defaults

# Start development server
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to see the application.

## 🛠️ Development Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run Django checks
python manage.py check

# Create/apply migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Import documents
python manage.py import_docs --source temp/docs --clear

# Load default system documents
python manage.py load_defaults

# Run development server
python manage.py runserver

# Run with specific port
python manage.py runserver 8080

# Run Celery worker (for background tasks)
celery -A config worker -l info

# Run Celery beat (for scheduled tasks)
celery -A config beat -l info

# Run flake8 linting
flake8 .

# Run black formatting
black .

# Run pytest
pytest tests/ -v

# Run specific test file
pytest tests/test_parsers.py -v

# Collect static files
python manage.py collectstatic

# Run with Gunicorn (production)
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4

# Create a new app
python manage.py startapp app_name

# Django shell
python manage.py shell

# Database shell
python manage.py dbshell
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

```env
DEBUG=True
SECRET_KEY=django-insecure-dev-secret-key-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DB_ENGINE=django.db.backends.sqlite3

# Optional: AI Features
OPENAI_API_KEY=your-openai-api-key
# Or use Anthropic
ANTHROPIC_API_KEY=your-anthropic-api-key

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0

# Email Configuration (for password reset)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

Production (.env.prod):

```env
DEBUG=False
SECRET_KEY=<generate-strong-secret-key>
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=docunotes_db
DB_USER=docunotes_user
DB_PASSWORD=<strong-password>
DB_HOST=db
DB_PORT=5432

# AI Features
OPENAI_API_KEY=<production-api-key>

# Redis
REDIS_URL=redis://redis:6379/0

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=<your-smtp-host>
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=<your-email>
EMAIL_HOST_PASSWORD=<your-password>

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

## 📦 Dependencies

Key Python packages (see `requirements.txt` for full list):

```txt
# Core Framework
Django==5.2.11
django-environ==0.13.0
djangorestframework==3.14.0

# Database
psycopg2-binary==2.9.9

# Document Parsing
pymupdf==1.24.1              # PDF parsing
python-docx==1.1.0           # DOCX parsing
ebooklib==0.18               # EPUB parsing
beautifulsoup4==4.12.3       # HTML/XML parsing
lxml==5.1.0                  # XML processing
openpyxl==3.1.5              # Excel files
pandas==2.1.4                # Data processing

# AI Integration (Optional)
openai==1.12.0               # OpenAI API
anthropic==0.18.0            # Anthropic API
tiktoken==0.6.0              # Token counting

# Background Tasks
celery==5.3.6                # Task queue
redis==5.0.1                 # Message broker

# Static Files & Storage
whitenoise==6.7.0            # Static file serving
Pillow==10.2.0               # Image processing

# Content Organization
django-treebeard==4.7.1      # MPTT trees

# Testing & Quality
pytest==8.0.2
pytest-django==4.7.0
selenium==4.25.0
flake8==7.1.1
black==24.2.0

# Production
gunicorn==23.0.0             # WSGI server
```

## 📊 Database Model Diagram

```
User (CustomUser)
  ├── one-to-many → UserProgress
  ├── one-to-many → DocumentCollection
  ├── one-to-many → ImportedDocument
  ├── one-to-many → Note (user-created notes)
  └── one-to-many → UserPreferences

DocumentCollection
  ├── foreign-key → User
  └── one-to-many → ImportedDocument

ImportedDocument
  ├── foreign-key → DocumentCollection
  ├── foreign-key → User
  └── one-to-many → Category (parsed from document)

Category (MP_Node tree)
  ├── foreign-key → User (nullable, for ownership)
  ├── self-referential → parent/children
  └── one-to-many → Topic

Topic
  ├── foreign-key → Category
  ├── foreign-key → ImportedDocument (nullable)
  ├── one-to-many → Note
  ├── one-to-many → Question
  └── one-to-many → UserProgress

Note
  ├── foreign-key → Topic
  ├── foreign-key → User (who created the note)
  └── many-to-one → parent Note (for threading)

Question
  ├── foreign-key → Topic
  └── one-to-many → Choice

UserProgress
  ├── foreign-key → User
  └── foreign-key → Topic
```

## 🎯 Use Cases

### For Students
1. **Import Study Materials**: Upload lecture notes, textbooks, and reference materials
2. **Organize Content**: Create hierarchical categories for different subjects
3. **Take Notes**: Add contextual notes while reading
4. **Practice Code**: Use integrated Python sandbox for practice
5. **Self-Assessment**: Take quizzes and track progress
6. **AI Assistance**: Get explanations and summaries using AI

### For Instructors
1. **Create Course Content**: Import and organize course materials
2. **Generate Questions**: Auto-generate quiz questions from content
3. **Track Student Progress**: Monitor student learning (future feature)
4. **Share Resources**: Provide default content accessible to all students

### For Self-Learners
1. **Build Personal Library**: Import books, articles, and documentation
2. **Structured Learning**: Organize content by topics and difficulty
3. **Active Reading**: Take notes while reading
4. **Code Practice**: Test code snippets in real-time
5. **Review**: Use AI summaries for quick review

## 🚧 Development Roadmap

### Phase 1: User Authentication ✅ (Completed)
- [x] User registration and login
- [x] Password reset
- [x] Email verification
- [x] User profile management

### Phase 2: Document Import System ✅ (Completed)
- [x] Multi-format parser factory
- [x] PDF parser enhancement
- [x] EPUB parser implementation
- [x] DOCX parser implementation
- [x] TXT parser implementation
- [x] Upload UI with progress tracking

### Phase 3: User-Specific Notes ✅ (Completed)
- [x] Note model enhancement
- [x] Contextual note placement
- [x] Rich text editor integration
- [x] Note CRUD operations
- [x] Note filtering and search

### Phase 4: Document Collections ✅ (Completed)
- [x] Collection model implementation
- [x] My Imports UI
- [x] Default Imports UI
- [x] Collection management

### Phase 5: AI Integration ✅ (Completed)
- [x] OpenAI/Anthropic integration
- [x] Note summarization
- [x] Content explanation
- [x] Q&A generation
- [x] Rate limiting and optimization

### Phase 6: Enhanced UI/UX ✅ (Completed)
- [x] Three-panel layout
- [x] Dark mode
- [x] Keyboard shortcuts
- [x] Mobile optimization
- [x] Accessibility improvements

### Phase 7: Search & Discovery ✅ (Completed)
- [x] Full-text search
- [x] Semantic search
- [x] Filters and facets
- [x] Search highlighting

### Phase 8: Collaboration ✅ (Completed)
- [x] Share documents with others
- [x] Collaborative notes
- [x] Discussion threads
- [x] Public/private documents

### Phase 9: Selenium Demo Automation + TinyLlama + Docker (Planned)
**Goal**: Deliver end-to-end Selenium UI demo tests for all features and run AI on local TinyLlama in a Dockerized setup.

#### 9.1 Selenium Test Foundation
- [x] Create Selenium test framework structure (page objects, fixtures, waits, utilities)
- [x] Add demo-focused test runner profiles (`demo`, `headless`, `ci`)
- [x] Add artifact capture (screenshots + logs) for each test flow

#### 9.2 Demo Data & Bootstrap
- [x] Add deterministic mock/demo data management command
- [x] Add demo users, collections, notes, shares, and search-ready content seeding
- [x] Import `temp/docs/Python_Succintly.pdf` as required demo source

#### 9.3 Full Feature Demo UI Tests (Selenium)
- [x] Auth demo flows (register/login/profile/email verification path)
- [x] Import demo flows (upload/import/status/history)
- [x] Notes demo flows (CRUD/filter/search/rich text/threaded replies)
- [x] Collections demo flows (My Imports/Default Imports/create/delete)
- [x] AI demo flows (summarize/explain/Q&A)
- [x] Search demo flows (full-text/semantic/facets/highlighting)
- [x] Collaboration demo flows (share/toggle visibility/shared access)
- [x] UX demo flows (three-panel navigation, dark mode, shortcuts, responsiveness checks)

#### 9.4 TinyLlama Integration (Local Free Tier)
- [x] Add `tinyllama` provider to AI service abstraction
- [x] Add configuration for local TinyLlama endpoint/model settings
- [x] Add fallback logic and tests for provider availability
- [x] **User codebase used as reference**: `temp/tiny-llm` inspected and normalized into runtime-ready `tiny-llm/` integration

#### 9.5 Dockerized End-to-End Demo Setup (Clubbed with TinyLlama)
- [x] Add/adjust Docker Compose to include app + TinyLlama runtime
- [x] Wire service-to-service configuration for local AI calls
- [x] Add one-command end-to-end demo startup (migrate/seed/run/tests)
- [ ] Validate Selenium demo playback against dockerized stack

#### 9.6 CI/Documentation
- [x] Add smoke subset for CI and full demo suite for local/nightly runs
- [x] Update README runbook with Selenium and TinyLlama + Docker instructions
- [x] Add troubleshooting guide for browser driver, containers, and local LLM issues

### Phase 10: End-User Flow Hardening (In Progress)
**Goal**: Close user journey gaps discovered in product/UX review so key actions remain discoverable and executable from every primary screen.

#### 10.1 Product + UX Flow Gap Notes
- [x] Gap identified: Authenticated dashboard (`/`) lacked primary navigation/actions (import/search/collaboration/profile/logout), creating dead-end behavior.
- [x] Gap identified: Search results were informative but not actionable (no direct way to open matching topic/note context).
- [x] Gap identified: Success/error feedback was inconsistent across pages, reducing confidence that user actions completed.

#### 10.2 Implemented Fixes
- [x] Added persistent dashboard action controls for import, collections, search, collaboration, profile, logout, and theme toggle.
- [x] Added direct action links from search results to topic detail/note context.
- [x] Added global message rendering in base layout to consistently surface action outcomes.

#### 10.3 Remaining Validation
- [ ] Run full Selenium demo suite against local setup and dockerized stack.
- [ ] Capture product-owner sign-off on updated primary journey.
- [ ] Capture UX sign-off on discoverability/accessibility of new action entry points.

## 🚀 Deployment

### Using Docker

```bash
# Build and start all services
docker-compose up --build -d

# View logs
docker-compose logs -f web

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Load default content
docker-compose exec web python manage.py load_defaults

# Stop services
docker-compose down
```

### Manual Deployment

```bash
# Set up production environment
export DEBUG=False
export SECRET_KEY='<your-secret-key>'
export ALLOWED_HOSTS='yourdomain.com'

# Install dependencies
pip install -r requirements.txt

# Collect static files
python manage.py collectstatic --noinput

# Run migrations
python manage.py migrate

# Start Gunicorn
gunicorn config.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --timeout 60 \
  --access-logfile - \
  --error-logfile -
```

## � Troubleshooting

### Common Issues

**Server won't start**
```bash
# Check if port is in use
lsof -i :8000

# Kill existing process
pkill -f "python.*runserver"

# Try different port
python manage.py runserver 8080
```

**Database errors**
```bash
# Reset migrations (CAUTION: loses data)
python manage.py migrate --fake core zero
python manage.py migrate

# Or delete SQLite database
rm db.sqlite3
python manage.py migrate
```

**Static files not loading**
```bash
# Collect static files
python manage.py collectstatic --noinput

# Check STATIC_ROOT setting
python manage.py diffsettings | grep STATIC
```

**Permission errors on file upload**
```bash
# Ensure media directory exists and is writable
mkdir -p media/documents media/profile_pictures
chmod 755 media media/documents media/profile_pictures
```

**TinyLlama not responding in Docker**
```bash
# Check tiny-llm logs
docker compose logs -f tiny-llm

# Ensure endpoint is reachable
curl http://localhost:8080/
```

**Selenium demo test skipped**
```bash
# Selenium playback requires explicit opt-in
RUN_SELENIUM_DEMO=1 python manage.py test tests.ui_automation -v 2
```

**Browser driver issues for Selenium**
```bash
# Run with Firefox alternative
RUN_SELENIUM_DEMO=1 SELENIUM_BROWSER=firefox python manage.py test tests.ui_automation -v 2

# If playback is too fast, increase delay (seconds between actions)
RUN_SELENIUM_DEMO=1 SELENIUM_HEADLESS=0 SELENIUM_DEMO_STEP_DELAY=1.5 python manage.py test tests.ui_demo -v 2
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=core --cov=users --cov-report=html

# Run specific test file
pytest tests/test_parsers.py -v

# Run specific test case
pytest tests/test_parsers.py::TestPDFParser::test_parse_pdf -v

# Seed deterministic demo data for UI playback
python manage.py seed_demo_data --reset

# Run Selenium UI demo playback tests (headless by default)
RUN_SELENIUM_DEMO=1 python manage.py test tests.ui_automation -v 2

# Optional: run with Firefox in headed mode
RUN_SELENIUM_DEMO=1 SELENIUM_BROWSER=firefox SELENIUM_HEADLESS=0 python manage.py test tests.ui_automation -v 2

# Slow-motion visible playback for live demo
RUN_SELENIUM_DEMO=1 SELENIUM_HEADLESS=0 SELENIUM_BROWSER=chrome SELENIUM_DEMO_STEP_DELAY=1.2 python manage.py test tests.ui_automation -v 2

# Dedicated full-feature showcase suite in separate directory
RUN_SELENIUM_DEMO=1 SELENIUM_HEADLESS=0 SELENIUM_BROWSER=chrome SELENIUM_DEMO_STEP_DELAY=1.2 python manage.py test tests.ui_demo -v 2

# One-command visible demo launcher (defaults to tests.ui_demo)
bash scripts/run_visible_demo.sh

# Optional: run existing ui_automation suite via launcher
bash scripts/run_visible_demo.sh tests.ui_automation

# Run both selenium suites (useful for CI/nightly)
RUN_SELENIUM_DEMO=1 python manage.py test tests.ui_automation tests.ui_demo -v 2

# Run full dockerized demo stack (web + db + tiny-llm + seeded data)
bash scripts/run_demo_stack.sh
```

### TinyLlama + Docker Demo Runbook

```bash
# Build and start TinyLlama-enabled stack
docker compose up --build -d db tiny-llm web

# Verify tiny-llm is up
curl http://localhost:8080/ || true

# Seed deterministic demo content in container
docker compose exec web python3 manage.py seed_demo_data --reset

# Run Selenium playback against dockerized web from host
RUN_SELENIUM_DEMO=1 python manage.py test tests.ui_automation -v 2
```

### TinyLlama Configuration

Set these environment variables (local or docker):

```env
AI_PROVIDER=tinyllama
TINYLLAMA_ENDPOINT=http://tiny-llm:8080/completion
TINYLLAMA_MODEL=
TINYLLAMA_TIMEOUT=20
```

## 📖 API Documentation

The application provides a REST API for programmatic access:

- `GET /api/documents/` - List all documents
- `POST /api/documents/upload/` - Upload a document
- `GET /api/documents/{id}/` - Get document details
- `DELETE /api/documents/{id}/` - Delete a document
- `GET /api/notes/` - List user notes
- `POST /api/notes/` - Create a note
- `PUT /api/notes/{id}/` - Update a note
- `DELETE /api/notes/{id}/` - Delete a note
- `POST /api/ai/summarize/` - Summarize notes with AI
- `POST /api/ai/explain/` - Explain content with AI

Full API documentation available at `/api/docs/` when running the server.

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes**
4. **Run tests**: `pytest tests/`
5. **Run linting**: `flake8 . && black . --check`
6. **Commit**: `git commit -m 'feat: add amazing feature'`
7. **Push**: `git push origin feature/amazing-feature`
8. **Open a Pull Request**

See [CONTRIBUTING.md](temp/instructions/docs/CONTRIBUTING.md) for detailed guidelines.

### Commit Message Format

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting)
- `refactor:` Code refactoring
- `test:` Test additions or changes
- `chore:` Build process or auxiliary tool changes

## 📋 Deployment Checklist

- [ ] Set `DEBUG=False` in production
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` with real domain
- [ ] Use PostgreSQL in production (not SQLite)
- [ ] Set up HTTPS/SSL with Let's Encrypt
- [ ] Configure `STATIC_ROOT` and run `collectstatic`
- [ ] Set up `MEDIA_ROOT` with proper permissions
- [ ] Configure email backend for notifications
- [ ] Set up Redis for Celery
- [ ] Start Celery worker and beat processes
- [ ] Configure database backup strategy
- [ ] Set up error monitoring (Sentry)
- [ ] Configure logging to file and/or external service
- [ ] Set up CDN for static files (optional)
- [ ] Enable rate limiting on API endpoints
- [ ] Configure firewall rules
- [ ] Set up automated backups
- [ ] Monitor disk space for media/database
- [ ] Configure health check endpoint
- [ ] Set up reverse proxy (Nginx)
- [ ] Load test the application

## 🔐 Security Best Practices

1. **Never commit secrets**: Use environment variables
2. **Keep dependencies updated**: Run `pip list --outdated` regularly
3. **Use HTTPS in production**: Configure SSL/TLS
4. **Validate all user inputs**: Prevent injection attacks
5. **Sanitize file uploads**: Check file types and scan for malware
6. **Rate limit API endpoints**: Prevent abuse
7. **Use strong passwords**: Enforce password policies
8. **Enable CSRF protection**: Django default is enabled
9. **Set secure cookie flags**: `SECURE_*` settings in production
10. **Regular security audits**: Use tools like `bandit` and `safety`

## 📈 Performance Tips

1. **Database Indexing**: Add indexes to frequently queried fields
2. **Query Optimization**: Use `select_related()` and `prefetch_related()`
3. **Caching**: Use Redis for caching frequently accessed data
4. **Async Processing**: Use Celery for heavy tasks (document parsing)
5. **CDN**: Serve static files from CDN
6. **Database Connection Pooling**: Use pgBouncer for PostgreSQL
7. **Compress Responses**: Enable gzip compression
8. **Optimize Images**: Compress profile pictures and thumbnails
9. **Monitor Performance**: Use Django Debug Toolbar in development
10. **Load Balancing**: Use multiple workers behind a load balancer

## 📚 Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [HTMX Documentation](https://htmx.org/docs/)
- [Bootstrap 5 Documentation](https://getbootstrap.com/docs/5.0/)
- [CodeMirror Documentation](https://codemirror.net/docs/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)
- [Development Plan](temp/instructions/docs/multi-user-document-system-plan.md)

## 📝 License

MIT License - see LICENSE file for details

## 👥 Authors & Contributors

- Initial development: [Your Name]
- Contributors: See CONTRIBUTORS.md

## 🙏 Acknowledgments

- Django community for the excellent framework
- HTMX for making interactive UIs simple
- All open-source library contributors

## 📞 Support

- **Issues**: [GitHub Issues](link-to-issues)
- **Discussions**: [GitHub Discussions](link-to-discussions)
- **Email**: support@example.com

---

**Current Status**: Phase 9 implementation in progress (Selenium demo + TinyLlama + Docker integration)  
**Last Updated**: February 26, 2026  
**Python Version**: 3.10+  
**Django Version**: 5.2.11

**Made with ❤️ using Django, HTMX, and Bootstrap**

