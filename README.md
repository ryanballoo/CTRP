# CyberNest CTRP - Cybersecurity Training & Risk Platform

A comprehensive cybersecurity training and phishing simulation platform designed to enhance organizational security awareness through AI-powered risk assessment, simulated phishing campaigns, and interactive training modules.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)

---

## 🎯 Overview

CyberNest CTRP is an enterprise-grade platform that combines:

- **Phishing Simulation**: Realistic email campaigns to test employee awareness
- **AI-Powered Risk Scoring**: Machine learning models for behavioral risk assessment
- **Interactive Training**: Comprehensive security training modules with quizzes
- **Real-Time Analytics**: Dashboard for monitoring organizational security metrics
- **Role-Based Access**: Separate interfaces for admins and employees

---

## ✨ Features

### For Security Administrators
- 📊 **Analytics Dashboard**: Real-time metrics on employee risk scores, campaign performance, and departmental analysis
- 🎯 **Phishing Campaign Management**: Create, launch, and monitor phishing simulations
- 👥 **Employee Management**: Bulk import, individual management, and department organization
- 📈 **Risk Assessment**: AI-powered risk scoring with trend analysis
- 🔔 **Real-Time Notifications**: Instant alerts when employees interact with phishing emails
- 📋 **Compliance Reporting**: Generate detailed reports for audit and compliance purposes

### For Employees
- 🎓 **Training Modules**: Interactive security awareness training with quizzes
- 📊 **Personal Risk Dashboard**: Track your security awareness progress
- 🔔 **Notification Center**: Receive security alerts and training reminders
- 📈 **Progress Tracking**: Monitor completion rates and quiz performance
- 🏆 **Achievement System**: Earn badges and track improvement over time

### Technical Features
- 🤖 **Machine Learning**: TensorFlow, scikit-learn, XGBoost for risk prediction
- ⚡ **Real-Time Processing**: Celery + Redis for background tasks
- 🔐 **Enterprise Security**: Argon2 hashing, JWT authentication, RBAC with Casbin
- 🌐 **WebSocket Support**: Live updates via Django Channels
- 📧 **Email Infrastructure**: Digital Ocean VPS with SendGrid API for reliable campaign delivery
- 🎨 **Modern UI**: React 19 with Tailwind CSS, Recharts, Framer Motion

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (React 19)                   │
│  - Admin Dashboard    - Employee Portal    - Analytics      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ REST API / WebSocket
                     │
┌────────────────────▼────────────────────────────────────────┐
│                    Backend (Django 5.2.4)                    │
│  - REST API        - WebSocket Handlers    - ML Models      │
│  - Authentication  - Risk Scoring          - Email Service  │
└────────────┬───────────────────┬───────────────────────────┘
             │                   │
      ┌──────▼──────┐     ┌──────▼──────┐
      │   MongoDB   │     │  Celery +   │
      │  (Primary)  │     │    Redis    │
      │             │     │ (Tasks/Queue)│
      └─────────────┘     └─────────────┘
```

**Technology Stack:**

**Backend:**
- Django 5.2.4 + Django REST Framework
- Python 3.11+
- MongoDB (pymongo)
- Celery 5.5.3 + Redis 6.2.0
- TensorFlow, PyTorch, scikit-learn
- Django Channels (WebSocket)

**Frontend:**
- React 19.1.0
- React Router DOM 7.6.3
- Axios 1.12.2
- Recharts 3.2.0
- Tailwind CSS 3.4.17
- Framer Motion 12.23.24

**ML/AI:**
- Risk scoring models (ensemble)
- NLP for email analysis (NLTK, spaCy)
- Anomaly detection
- Behavioral clustering

---

## 📦 Prerequisites

### Required Software
- **Python**: 3.11 or higher
- **Node.js**: 18.x or higher
- **MongoDB**: 6.0 or higher (Atlas or local)
- **Redis**: 6.2 or higher
- **Git**: Latest version

### Development Tools (Recommended)
- **VS Code** with Python, ESLint, Prettier extensions
- **Postman** for API testing
- **MongoDB Compass** for database management
- **Redis Insight** for queue monitoring
- **ngrok** for tunneling local dev to VPS (optional)

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd dubai-t3-team-1
```

### 2. Backend Setup

```bash
# Navigate to Backend directory
cd Backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Windows CMD:
.venv\Scripts\activate.bat
# Linux/macOS:
source .venv/bin/activate

# Install Python dependencies
pip install -r ../requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your configuration (see Configuration section)
```

### 3. Frontend Setup

```bash
# Navigate to Frontend directory
cd ../Frontend

# Install Node dependencies
npm install

# Create environment file
cp .env.example .env
# Edit .env with your configuration
```

### 4. Redis Setup

**Windows (using Chocolatey):**
```powershell
# Run the setup script
cd ../Backend
.\setup_redis_chocolatey.bat
```

**Linux/macOS:**
```bash
# Install via package manager
# Ubuntu/Debian:
sudo apt-get install redis-server
# macOS:
brew install redis

# Start Redis
redis-server
```

### 5. ngrok Setup (Optional - For VPS Tunneling)

If you need to expose your local development server to a remote VPS or external network:

```bash
# Install ngrok
# Download from: https://ngrok.com/download

# Authenticate (sign up for free account at ngrok.com)
ngrok config add-authtoken YOUR_AUTH_TOKEN

# Tunnel your Django backend
ngrok http 8000

# Tunnel your React frontend
ngrok http 3000
```

This creates a public URL that tunnels to your local development server, useful for:
- Testing webhooks from external services
- Sharing development progress with remote team
- Accessing local dev environment from VPS

### 6. Email Server Setup (Digital Ocean VPS)

The project uses a Digital Ocean VPS as the email server with SendGrid API:

**VPS Configuration:**
1. Set up Digital Ocean Droplet (Ubuntu recommended)
2. Configure firewall rules for SMTP ports (25, 587, 465)
3. Install and configure email relay service
4. Add SendGrid API key to VPS environment
5. Configure DNS records (SPF, DKIM, DMARC) for email deliverability

**SendGrid Setup:**
1. Create account at [sendgrid.com](https://sendgrid.com)
2. Generate API key with full Mail Send permissions
3. Verify sender domain for production use
4. Add API key to backend `.env` file

---

## ⚙️ Configuration

### Backend Configuration (.env)

Create `Backend/.env` with the following:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017/
MONGODB_DB_NAME=ctrp_db

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Email Service
# SendGrid (via Digital Ocean VPS)
SENDGRID_API_KEY=your-sendgrid-api-key
EMAIL_FROM=noreply@cybernest.com
EMAIL_SERVER_HOST=your-digitalocean-vps-ip

# Mailjet (alternative)
# MAILJET_API_KEY=your-mailjet-api-key
# MAILJET_SECRET_KEY=your-mailjet-secret-key

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

# ML Model Configuration
MLFLOW_TRACKING_URI=./mlruns
MODEL_REGISTRY_PATH=./ml/models

# Security
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

### Frontend Configuration (.env)

Create `Frontend/.env` with:

```env
REACT_APP_API_URL=http://127.0.0.1:8000
REACT_APP_WS_URL=ws://127.0.0.1:8000
REACT_APP_ENV=development
```

### MongoDB Setup

**Option 1: MongoDB Atlas (Cloud - Recommended for Development)**
1. Create free account at [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
2. Create cluster and get connection string
3. Update `MONGODB_URI` in `.env`

**Option 2: Local MongoDB**
```bash
# Install MongoDB Community Edition
# Follow instructions at: https://docs.mongodb.com/manual/installation/

# Start MongoDB
mongod --dbpath /path/to/data/directory
```

---

## 🏃 Running the Application

### Development Mode (Full Stack)

You'll need **5 terminal windows** to run all services:

**Terminal 1 - Redis Server:**
```bash
# Windows
cd Backend/redis
redis-server

# Linux/macOS
redis-server
```

**Terminal 2 - Django Backend:**
```bash
cd Backend
python manage.py runserver
# Server runs at: http://127.0.0.1:8000
```

**Terminal 3 - Celery Worker:**
```bash
cd Backend
celery -A celery_tasks worker --loglevel=info --pool=solo
```

**Terminal 4 - Celery Beat (Scheduler):**
```bash
cd Backend
celery -A celery_tasks beat --loglevel=info
```

**Terminal 5 - React Frontend:**
```bash
cd Frontend
npm start
# Runs at: http://localhost:3000
```

### Quick Start Scripts

**Windows PowerShell:**
```powershell
# Or individually:
.\Backend\start_scheduler.bat   # Celery Beat
.\Backend\start_celery.bat      # Celery Worker
```

### Initial Data Seeding

```bash
cd Backend

# Seed database with sample data
python seed_data.py

# Generate sample analytics
python seed_analytics_data.py

# Create admin user
python manage.py createsuperuser
```

---

## 📁 Project Structure

```
dubai-t3-team-1/
├── Backend/                      # Django backend
│   ├── Backend/                  # Project settings
│   │   ├── settings.py          # Main configuration
│   │   ├── urls.py              # URL routing
│   │   └── celery_app.py        # Celery configuration
│   ├── analytics/               # Analytics endpoints
│   ├── database/                # Database models
│   │   └── models/              # MongoDB models
│   ├── middleware/              # Custom middleware
│   ├── ml/                      # Machine learning models
│   ├── notifications/           # Notification system
│   ├── quiz/                    # Quiz management
│   ├── server/                  # Server utilities
│   ├── simulations/             # Phishing simulation engine
│   ├── tasks/                   # Celery tasks
│   ├── training/                # Training module management
│   ├── users/                   # User management
│   ├── utils/                   # Utility functions
│   ├── celery_tasks.py          # Celery task definitions
│   └── manage.py                # Django management
│
├── Frontend/                     # React frontend
│   ├── public/                  # Static assets
│   ├── src/                     # React source code
│   │   ├── components/          # Reusable components
│   │   │   ├── admin/           # Admin components
│   │   │   ├── common/          # Shared components
│   │   │   └── user/            # Employee components
│   │   ├── context/             # React Context API
│   │   ├── pages/               # Page components
│   │   │   ├── admin/           # Admin pages
│   │   │   └── user/            # Employee pages
│   │   ├── services/            # API service layer
│   │   ├── App.jsx              # Main app component
│   │   └── index.js             # Entry point
│   ├── package.json             # Node dependencies
│   └── tailwind.config.js       # Tailwind configuration
│
├── Security/                     # Security configurations
│   ├── encryption/              # Encryption utilities
│   ├── rbac/                    # Role-based access control
│   └── tls/                     # TLS certificates
│
├── requirements.txt             # Consolidated Python deps
└── README.md                    # This file
```

---

## 📚 API Documentation

### Base URL
```
Development: http://127.0.0.1:8000/api/
Production: https://your-domain.com/api/
```

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/users/login/` | User login |
| POST | `/api/users/signup/` | Admin registration |
| POST | `/api/users/logout/` | User logout |
| GET | `/api/users/profile/` | Get user profile |
| POST | `/api/users/refresh-token/` | Refresh JWT token |

### Analytics Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/organization-analytics/` | Organization dashboard data |
| GET | `/api/analytics/module-performance/` | Training module stats |
| GET | `/api/analytics/user-analytics/` | User activity metrics |

### Simulation Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/simulations/create/` | Create phishing campaign |
| GET | `/api/simulations/list/` | List all campaigns |
| GET | `/api/simulations/{id}/` | Get campaign details |
| POST | `/api/simulations/{id}/launch/` | Launch campaign |

### Training Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/training/modules/` | List training modules |
| GET | `/api/training/module/{id}/` | Get module content |
| POST | `/api/quiz/submit/` | Submit quiz answers |

### Risk Scoring Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/ml/risk/my-score/` | Get employee risk score |
| GET | `/api/ml/risk/organization-overview/` | Organization risk metrics |
| GET | `/api/ml/risk/my-trends/` | Personal risk trends |

Full API documentation available at: `http://127.0.0.1:8000/api/docs/` (when running)

---

## 🧪 Testing

### Backend Tests

```bash
cd Backend

# Run all tests
python run_tests.py all

# Run specific test suites
python run_tests.py login
python run_tests.py signup
python run_tests.py analytics

# Run with coverage
python run_tests.py coverage

# Using pytest directly
pytest tests/ -v
pytest tests/test_login.py -v
```

### Frontend Tests

```bash
cd Frontend

# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test file
npm test -- LoginPage.test.js
```

### Integration Tests

```bash
# E2E tests (requires both backend and frontend running)
cd Backend
pytest tests/integration/ -v
```

---

## 🚢 Deployment

### Production Deployment Checklist

**Backend:**
- [ ] Set `DEBUG=False` in settings
- [ ] Configure proper `SECRET_KEY`
- [ ] Set up production database (MongoDB Atlas)
- [ ] Configure production Redis instance
- [ ] Set up SSL/TLS certificates
- [ ] Configure CORS for production domain
- [ ] Set up monitoring (Sentry, New Relic)
- [ ] Configure email service (SendGrid/Mailjet)
- [ ] Set up log aggregation
- [ ] Run database migrations
- [ ] Collect static files: `python manage.py collectstatic`

**Frontend:**
- [ ] Build production bundle: `npm run build`
- [ ] Configure production API URL
- [ ] Set up CDN for static assets
- [ ] Enable gzip compression
- [ ] Configure caching headers
- [ ] Set up error tracking

**Infrastructure:**
- [ ] Set up load balancer
- [ ] Configure auto-scaling
- [ ] Set up backup strategy
- [ ] Implement monitoring and alerting
- [ ] Configure firewall rules
- [ ] Set up CI/CD pipeline
- [ ] Verify Digital Ocean VPS email server configuration
- [ ] Test SendGrid API integration and deliverability

### Docker Deployment (Optional)

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## 🤝 Contributing

### Development Workflow

1. **Fork the repository**
2. **Create feature branch**: `git checkout -b feature/your-feature-name`
3. **Make changes** with clear, descriptive commits
4. **Run tests**: Ensure all tests pass
5. **Push changes**: `git push origin feature/your-feature-name`
6. **Create Pull Request** with description of changes

### Code Standards

**Python (Backend):**
- Follow PEP 8 style guide
- Use type hints where applicable
- Write docstrings for functions/classes
- Keep functions small and focused
- Add unit tests for new features

**JavaScript (Frontend):**
- Use ESLint configuration
- Follow React best practices
- Use functional components with hooks
- Write PropTypes or TypeScript
- Add component tests

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:** `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

**Example:**
```
feat(analytics): Add daily activity timeline graph

- Implemented get_daily_activity_timeline() in email_tracking.py
- Added API endpoint for 7-day activity data
- Updated frontend to display real-time metrics

Closes #123
```

---

## 🔒 Security

### Security Features

- **Authentication**: JWT with refresh tokens
- **Password Hashing**: Argon2 (OWASP recommended)
- **RBAC**: Casbin-based access control
- **CSRF Protection**: Django CSRF middleware
- **XSS Prevention**: React DOM escaping
- **SQL Injection**: MongoDB parameterized queries
- **Rate Limiting**: Token bucket algorithm
- **Encryption**: AES-256 for sensitive data

### Reporting Security Issues

Please report security vulnerabilities to: **security@cybernest.com**

Do not create public GitHub issues for security problems.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Team

**Dubai T3 Team 1 - Capstone Project**

- Project Lead: Ryan Balloo
- Backend Development: [Team Members]
- Frontend Development: [Team Members]
- ML/AI Engineering: [Team Members]
- DevOps: [Team Members]

---

## 📞 Support

- **Documentation**: [Project Wiki](https://github.com/your-org/dubai-t3-team-1/wiki)
- **Issues**: [GitHub Issues](https://github.com/your-org/dubai-t3-team-1/issues)
- **Email**: support@cybernest.com

---

## 🙏 Acknowledgments

- Django Software Foundation
- React Team
- MongoDB
- Celery Project
- TensorFlow Team
- All open-source contributors

---

**Version**: 1.0.0  
**Last Updated**: November 29, 2025  
**Status**: ✅ Production Ready
