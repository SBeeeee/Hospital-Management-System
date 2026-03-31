# 🏥 Hospital Management System

A comprehensive web-based Hospital Management System built with Flask (Backend) and Vue.js (Frontend), featuring role-based access control, appointment scheduling, treatment management, and automated background jobs.

---

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Default Credentials](#default-credentials)
- [User Roles & Features](#user-roles--features)
- [API Endpoints](#api-endpoints)
- [Database Schema](#database-schema)
- [Background Jobs](#background-jobs)
- [Screenshots](#screenshots)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## ✨ Features

### Core Functionality
- 🔐 **JWT-based Authentication** - Secure token-based authentication
- 👥 **Role-Based Access Control** - Three user roles (Admin, Doctor, Patient)
- 📅 **Appointment Management** - Book, reschedule, and cancel appointments
- 💊 **Treatment Records** - Complete medical history tracking
- 🏥 **Department Management** - Organize doctors by specializations
- 📊 **Dashboard Analytics** - Role-specific statistics and insights
- 🔍 **Advanced Search** - Search doctors by name, specialization, department
- ⚡ **Redis Caching** - Improved performance with intelligent caching
- 📧 **Automated Reminders** - Daily appointment notifications
- 📄 **Monthly Reports** - Automated activity reports for doctors
- 📥 **CSV Export** - Export treatment history asynchronously

### Business Logic
- ✅ Prevent double booking conflicts
- ✅ Dynamic appointment status tracking
- ✅ Doctor availability management (7-day schedule)
- ✅ Treatment history with prescriptions
- ✅ Patient medical records
- ✅ Emergency contact information

---

## 🛠️ Tech Stack

### Backend
- **Framework:** Flask 3.0.0
- **Database:** SQLite (SQLAlchemy ORM)
- **Authentication:** Flask-JWT-Extended
- **Caching:** Redis + Flask-Caching
- **Background Jobs:** Celery 5.3.4
- **API:** RESTful API with JSON responses

### Frontend
- **Framework:** Vue.js 3
- **State Management:** Vuex 4
- **Routing:** Vue Router 4
- **HTTP Client:** Axios
- **UI Framework:** Bootstrap 5.3
- **Icons:** Bootstrap Icons
- **Build Tool:** Vite

### Infrastructure
- **Message Broker:** Redis
- **Task Queue:** Celery Beat (Scheduler)
- **CORS:** Flask-CORS

---

## 📁 Project Structure

```
hospital_management_system/
│
├── backend/
│   ├── app.py                  # Main Flask application
│   ├── config.py               # Configuration settings
│   ├── models.py               # Database models
│   ├── auth.py                 # Authentication & authorization
│   ├── cache.py                # Redis caching utilities
│   ├── tasks.py                # Celery background tasks
│   ├── requirements.txt        # Python dependencies
│   ├── instance/               # Database storage (auto-created)
│   │   └── hospital.db
│   └── templates/              # Email templates (optional)
│
├── frontend/
│   ├── public/                 # Static assets
│   ├── src/
│   │   ├── main.js            # Vue app entry point
│   │   ├── App.vue            # Root component
│   │   ├── router/
│   │   │   └── index.js       # Route definitions
│   │   ├── store/
│   │   │   └── index.js       # Vuex store
│   │   ├── services/
│   │   │   └── api.js         # API service layer
│   │   ├── components/
│   │   │   ├── Navbar.vue     # Navigation bar
│   │   │   └── Footer.vue     # Footer component
│   │   └── views/vuefiles       # Page components
│   ├── index.html             # HTML entry point
│   ├── vite.config.js         # Vite configuration
│   └── package.json           # Node dependencies
│
├── celery_worker.py           # Celery worker entry point
├── celery_beat.py             # Celery beat scheduler
└── README.md                  # This file
```

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 16+** - [Download Node.js](https://nodejs.org/)
- **Redis Server** - Required for caching and Celery
  - Windows: [Download Redis](https://github.com/microsoftarchive/redis/releases) or [Memurai](https://www.memurai.com/)
  - Mac: `brew install redis`
  - Linux: `sudo apt-get install redis-server`
- **Git** - [Download Git](https://git-scm.com/downloads)

---

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd hospital_management_system
```

### Step 2: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

python app.py
```

### Step 3: Frontend Setup

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install Node.js dependencies
npm install
npm run dev
```

### Step 4: Redis Setup

**Windows:**
```bash
# Download and install Redis or Memurai
# Start Redis server (run redis-server.exe)
```

**Mac:**
```bash
brew install redis
brew services start redis
```

**Linux:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

**Verify Redis is running:**
```bash
redis-cli ping
# Should return: PONG
```

---

## ⚙️ Configuration

### Backend Configuration

Edit `backend/config.py` to customize settings:

```python
# Database
SQLALCHEMY_DATABASE_URI = 'sqlite:///instance/hospital.db'

# Redis
REDIS_URL = 'redis://localhost:6379/0'

# JWT
JWT_SECRET_KEY = 'your-secret-key-here'  # Change in production

# Email Settings (for monthly reports)
MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 587
MAIL_USERNAME = 'your-email@gmail.com'
MAIL_PASSWORD = 'your-app-password'

# Google Chat Webhook (for daily reminders)
GOOGLE_CHAT_WEBHOOK = 'your-webhook-url'
```

### Frontend Configuration

The frontend is configured to proxy API requests to `http://localhost:5000` via `vite.config.js`. No changes needed for local development.

---

## 🎬 Running the Application

You need to run **4 separate processes** in different terminals:

### Terminal 1: Backend API

```bash
cd backend
# Activate virtual environment first
python app.py
```
✅ Backend running on: `http://localhost:5000`

### Terminal 2: Celery Worker

```bash
# From project root directory
celery -A backend.tasks worker --loglevel=info --pool=solo
```
✅ Worker is processing background jobs

**Note:** On Windows, always use `--pool=solo`. On Mac/Linux, you can omit it.

### Terminal 3: Celery Beat (Scheduler)

```bash
# From project root directory
celery -A backend.tasks beat --loglevel=info
```
✅ Scheduler running for periodic tasks

### Terminal 4: Frontend Development Server

```bash
cd frontend
npm run dev
```
✅ Frontend running on: `http://localhost:5173`

### Access the Application

Open your browser and navigate to:
```
http://localhost:5173
```

---

## 🔑 Default Credentials

### Admin Account (Pre-created)

The admin account is automatically created when you first run the application.

```
Username: admin
Password: admin123
```

⚠️ **Security Warning:** Change the default admin password immediately in production!

### Creating Additional Users

**Doctors:**
- Must be created by Admin through the admin panel
- Login with credentials set by admin

**Patients:**
- Can self-register at `/register`
- Or can be created by Admin

---

## 👥 User Roles & Features

### 🔧 Admin Features

**Dashboard:**
- View total doctors, patients, and appointments
- See today's appointments
- Monitor upcoming appointments (7 days)
- Recent appointment activity

**Doctor Management:**
- Add new doctors with details
- Edit doctor profiles
- Remove/deactivate doctors
- Search doctors by name or specialization
- Assign departments

**Patient Management:**
- View all registered patients
- Search patients by name, phone, or email
- Edit patient information
- View patient appointment history
- Remove/deactivate patients

**Appointment Management:**
- View all appointments (past, present, future)
- Filter by status, doctor, patient, date range
- Monitor appointment conflicts

**Department Management:**
- Create medical departments/specializations
- View doctors per department

---

### 👨‍⚕️ Doctor Features

**Dashboard:**
- View today's appointments
- See upcoming appointments (7 days)
- Total patient count
- Monthly appointment statistics

**Appointment Management:**
- View all assigned appointments
- Filter by date range and status
- Mark appointments as completed
- Cancel appointments if needed

**Treatment Management:**
- Add diagnosis for completed appointments
- Write prescriptions
- Add treatment notes
- Schedule follow-up appointments
- View patient medical history

**Availability Management:**
- Set availability for next 7 days
- Define time slots (start time, end time)
- Mark dates as available/unavailable

**Patient Records:**
- View list of all assigned patients
- Access patient medical history
- Track treatment progress

---

### 🏥 Patient Features

**Dashboard:**
- View upcoming appointments
- See recent appointments
- Browse available departments
- Quick access to book appointments

**Profile Management:**
- Update personal information
- Add/edit medical history
- Update emergency contact
- Manage blood group and other details

**Appointment Management:**
- Search doctors by specialization
- View doctor profiles and availability
- Book appointments with preferred doctors
- Reschedule existing appointments
- Cancel appointments

**Treatment History:**
- View all past treatments
- See diagnosis and prescriptions
- Access treatment notes
- Export treatment history as CSV
- Download CSV reports

---

## 🔌 API Endpoints

### Authentication

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| POST | `/api/register` | Register new patient | Public |
| POST | `/api/login` | User login | Public |
| POST | `/api/logout` | User logout | Authenticated |

### Admin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/dashboard` | Dashboard statistics |
| GET | `/api/admin/doctors` | List all doctors |
| POST | `/api/admin/doctors` | Add new doctor |
| GET | `/api/admin/doctors/{id}` | Get doctor details |
| PUT | `/api/admin/doctors/{id}` | Update doctor |
| DELETE | `/api/admin/doctors/{id}` | Remove doctor |
| GET | `/api/admin/patients` | List all patients |
| GET | `/api/admin/patients/{id}` | Get patient details |
| PUT | `/api/admin/patients/{id}` | Update patient |
| DELETE | `/api/admin/patients/{id}` | Remove patient |
| GET | `/api/admin/appointments` | List all appointments |

### Doctor Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/doctor/dashboard` | Doctor dashboard |
| GET | `/api/doctor/appointments` | List doctor's appointments |
| GET | `/api/doctor/availability` | Get availability |
| POST | `/api/doctor/availability` | Set availability |
| PUT | `/api/doctor/appointment/{id}/complete` | Complete appointment |
| POST | `/api/doctor/treatment` | Add treatment record |
| GET | `/api/doctor/patients` | List assigned patients |

### Patient Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/patient/dashboard` | Patient dashboard |
| GET | `/api/patient/profile` | Get profile |
| PUT | `/api/patient/profile` | Update profile |
| GET | `/api/patient/appointments` | List appointments |
| POST | `/api/patient/appointments` | Book appointment |
| PUT | `/api/patient/appointments/{id}` | Reschedule appointment |
| DELETE | `/api/patient/appointments/{id}` | Cancel appointment |
| GET | `/api/patient/treatment-history` | View treatment history |
| POST | `/api/patient/export-csv` | Export treatments as CSV |
| GET | `/api/patient/export-status/{task_id}` | Check export status |
| GET | `/api/patient/download-csv/{task_id}` | Download CSV file |

### Common Endpoints

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/departments` | List departments | Authenticated |
| POST | `/api/departments` | Create department | Admin only |
| GET | `/api/doctors` | Search doctors | Authenticated |
| GET | `/api/doctors/{id}` | Doctor details | Authenticated |
| GET | `/api/specializations` | List specializations | Authenticated |

---

## 🗄️ Database Schema

### Tables

**users**
- id, username, email, password_hash, role, is_active, created_at, updated_at

**doctors**
- id, user_id, full_name, specialization, department_id, phone, qualification, experience_years, consultation_fee, bio

**patients**
- id, user_id, full_name, phone, date_of_birth, gender, address, blood_group, emergency_contact, medical_history

**departments**
- id, name, description, created_at

**appointments**
- id, patient_id, doctor_id, appointment_date, appointment_time, status, reason, notes, created_at, updated_at

**treatments**
- id, appointment_id, patient_id, doctor_id, diagnosis, prescription, treatment_notes, follow_up_date, created_at

**doctor_availability**
- id, doctor_id, date, start_time, end_time, is_available, created_at

**export_jobs**
- id, user_id, task_id, status, file_path, created_at, completed_at

### Relationships

```
User (1) ──→ (1) Doctor
User (1) ──→ (1) Patient
Department (1) ──→ (Many) Doctors
Doctor (1) ──→ (Many) Appointments
Patient (1) ──→ (Many) Appointments
Appointment (1) ──→ (1) Treatment
Doctor (1) ──→ (Many) Doctor_Availability
```

---

## ⏰ Background Jobs

### 1. Daily Appointment Reminders

**Schedule:** Every day at 9:00 AM  
**Task:** `send_daily_appointment_reminders`

**Function:**
- Fetches all appointments scheduled for today
- Sends reminders via Google Chat webhook or email
- Reminds patients 15 minutes before appointment time

**Configuration:**
Set your Google Chat webhook in `config.py`:
```python
GOOGLE_CHAT_WEBHOOK = 'https://chat.googleapis.com/v1/spaces/...'
```

### 2. Monthly Activity Reports

**Schedule:** 1st day of every month at 8:00 AM  
**Task:** `send_monthly_activity_reports`

**Function:**
- Generates report for previous month
- Includes: total appointments, completed appointments, treatments provided
- Sends HTML report via email to doctors

**Configuration:**
Set email credentials in `config.py`:
```python
MAIL_USERNAME = 'your-email@gmail.com'
MAIL_PASSWORD = 'your-app-password'
```

### 3. CSV Export (User-Triggered)

**Trigger:** Patient clicks "Export as CSV"  
**Task:** `export_patient_treatments_csv`

**Function:**
- Asynchronous job processes in background
- Generates CSV with treatment history
- Updates job status (Pending → Processing → Completed)
- Patient can download when ready

---

## 🎨 Screenshots

### Login Page
```
[Admin/Doctor/Patient Login Interface]
- Clean Bootstrap design
- Username and password fields
- Link to patient registration
```

### Admin Dashboard
```
[Statistics Cards]
- Total Doctors
- Total Patients
- Total Appointments
- Upcoming Appointments

[Recent Appointments Table]
- Patient name, Doctor, Date, Time, Status
```

### Doctor Dashboard
```
[Today's Appointments]
- Patient details
- Time slots
- Action buttons (Complete, Add Treatment)

[Statistics]
- Today's count, Weekly upcoming, Total patients, Monthly stats
```

### Patient Dashboard
```
[Upcoming Appointments]
- Doctor name, Specialization, Date, Time
- Cancel option

[Available Departments]
- Cards showing departments and doctor count
```

### Book Appointment
```
[Doctor Search]
- Filter by specialization, department
- Doctor cards with details
- Available time slots display

[Booking Modal]
- Date and time selection
- Reason for visit
- Additional notes
```

---

## 🐛 Troubleshooting

### Redis Connection Error

**Error:** `redis.exceptions.ConnectionError: Error connecting to Redis`

**Solution:**
```bash
# Check if Redis is running
redis-cli ping

# If not running:
# Windows: Start redis-server.exe
# Mac: brew services start redis
# Linux: sudo systemctl start redis
```

---

### Celery Worker Not Starting

**Error:** `kombu.exceptions.OperationalError`

**Solution:**
1. Ensure Redis is running
2. On Windows, always use `--pool=solo`:
```bash
celery -A backend.tasks worker --loglevel=info --pool=solo
```

---

### Database Not Found

**Error:** `sqlite3.OperationalError: no such table`

**Solution:**
Delete the database and let it recreate:
```bash
# From backend directory
rm instance/hospital.db
python app.py  # Will recreate database and admin
```

---

### Frontend Can't Connect to Backend

**Error:** `Network Error` or `CORS policy blocked`

**Solution:**
1. Ensure backend is running on port 5000
2. Check `vite.config.js` proxy settings
3. Verify Flask-CORS is enabled in `app.py`

---

### Admin Not Created

**Solution:**
The admin is created automatically on first run. If not created:
```bash
# In Python shell
from app import app, db
from models import User

with app.app_context():
    admin = User(username='admin', email='admin@hospital.com', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
```

---

### Module Not Found Error

**Error:** `ModuleNotFoundError: No module named 'flask'`

**Solution:**
Ensure virtual environment is activated and dependencies installed:
```bash
# Backend
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

---

### Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Windows - Kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:5000 | xargs kill -9
```

---

## 📝 Development Notes

### Adding New Features

1. **Backend:**
   - Add route in `app.py`
   - Update models in `models.py` if needed
   - Add to `api.js` on frontend

2. **Frontend:**
   - Create new Vue component in `views/`
   - Add route in `router/index.js`
   - Update navigation in `Navbar.vue`

### Database Migrations

If you modify models:
```bash
# Delete old database
rm backend/instance/hospital.db

# Restart backend - it will recreate
python backend/app.py
```

### Testing

```bash
# Backend tests (if implemented)
pytest

# Frontend tests (if implemented)
npm run test
```

---

## 🚀 Deployment

### Backend Deployment

1. Change `DEBUG = False` in `app.py`
2. Use production WSGI server (gunicorn):
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

3. Use production database (PostgreSQL/MySQL)
4. Set environment variables for secrets

### Frontend Deployment

```bash
npm run build
# Deploy dist/ folder to static hosting (Netlify, Vercel, etc.)
```

### Redis Deployment

Use managed Redis services:
- AWS ElastiCache
- Redis Labs
- Azure Cache for Redis

---

## 📄 License

This project is created for educational purposes as part of the MAD-2 course requirements.

---

## 👥 Contributors

- Your Name - Initial work

---

## 🙏 Acknowledgments

- IIT Madras MAD-2 Course
- Flask Documentation
- Vue.js Documentation
- Bootstrap Team
- Celery Documentation

---

## 📞 Support

For issues and questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review the project documentation
3. Contact course instructors

---

## 📊 Project Status

✅ **Complete** - All core features implemented  
✅ **Tested** - Functional on Windows/Mac/Linux  
✅ **Documented** - Comprehensive documentation provided  

---
