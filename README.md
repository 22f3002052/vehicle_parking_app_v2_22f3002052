# Vehicle Parking Management System

A comprehensive parking management system built with Flask backend and Vue.js frontend. This application enables users to find, book, and manage parking spots while providing administrators with tools to manage parking lots, spots, and view analytics.

## Technologies Used

### Backend
- **Flask** - RESTful API framework
- **SQLite** - Database management system
- **Flask-Security** - Authentication and authorization
- **Flask-Caching** - Redis-based caching for performance optimization
- **Celery** - Asynchronous task queue for background jobs
- **Redis** - Message broker and caching backend
- **MailHog** - SMTP testing server for email notifications

### Frontend
- **Vue.js 3** - Progressive JavaScript framework
- **Vue Router** - Client-side routing
- **Bootstrap 5** - Responsive UI framework
- **Chart.js** - Data visualization library
- **HTML/CSS/JavaScript** - Core web technologies

## Features

### User Features
- User registration and authentication
- Search parking lots by location
- Real-time spot availability
- Book and release parking spots
- View booking history
- Personal dashboard with analytics
- Export booking history as CSV
- Email notifications (daily reminders, monthly reports)

### Admin Features
- Manage parking lots (create, edit, delete)
- Manage parking spots
- View all reservations
- Cancel reservations
- Analytics dashboard with revenue and utilization charts
- Export parking lot data as CSV

### Automated Tasks
- **Daily Reminders**: Email users who haven't booked a spot
- **Monthly Reports**: Comprehensive activity reports with spending analytics

## Prerequisites

- Python 3.8+
- Node.js 16+
- Redis Server
- MailHog (for email testing)

## Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd Project
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r req.txt

# Set up environment variables
# Create .env file with:
# SECRET_KEY=your_secret_key
# SECURITY_PASSWORD_SALT=your_salt
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### 4. Redis Setup

```bash
# Install Redis (Ubuntu/Debian)
sudo apt-get install redis-server

# Start Redis
redis-server
```

### 5. MailHog Setup

```bash
# Install MailHog (Linux)
# Download from https://github.com/mailhog/MailHog/releases

# Run MailHog
mailhog
# Access web UI at http://localhost:8025
```

## Running the Application

You need to run **5 separate processes** in different terminals:

### Terminal 1: Backend Server
```bash
cd backend
source venv/bin/activate
python app.py
# Runs on http://localhost:5000
```

### Terminal 2: Frontend Server
```bash
cd frontend
npm run dev
# Runs on http://localhost:5173
```

### Terminal 3: Celery Worker
```bash
cd backend
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

### Terminal 4: Celery Beat (Scheduler)
```bash
cd backend
source venv/bin/activate
celery -A app.celery_app beat --loglevel=info
```

### Terminal 5: MailHog (Email Testing)
```bash
mailhog
# Web UI: http://localhost:8025
```

## Default Admin Credentials

- **Email**: admin@gmail.com
- **Password**: admin

## API Endpoints

### Authentication
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/login` | User/Admin login | No |
| POST | `/api/auth/register` | User registration | No |

### Parking Lots
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/lots` | Get all parking lots | Yes |
| POST | `/api/lots` | Create new parking lot | Admin |
| GET | `/api/lots/<int:id>` | Get specific lot | Yes |
| PUT | `/api/lots/<int:id>` | Update parking lot | Admin |
| DELETE | `/api/lots/<int:id>` | Delete parking lot | Admin |

### Parking Spots
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/spots` | Get all spots | Admin |
| POST | `/api/lots/<int:lot_id>/spots` | Add spots to lot | Admin |
| GET | `/api/spots/<int:id>` | Get specific spot | Yes |
| PUT | `/api/spots/<int:id>` | Update spot | Admin |
| DELETE | `/api/spots/<int:id>` | Delete spot | Admin |

### Reservations
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/reservations` | Get all reservations | Admin |
| POST | `/api/reservations/start` | Start a reservation | User |
| POST | `/api/reservations/end/<int:id>` | End a reservation | User |
| GET | `/api/users/<int:user_id>/reservations` | Get user reservations | User/Admin |
| POST | `/api/reservation/quick-book` | Quick book available spot | User |

### Users
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/users` | Get all users | Admin |
| GET | `/api/users/<int:id>` | Get user details | User/Admin |
| PUT | `/api/users/<int:id>` | Update user | User/Admin |
| DELETE | `/api/users/<int:id>` | Delete user | User/Admin |
| GET | `/api/users/<int:user_id>/stats` | Get user statistics | User/Admin |

### Profile
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/user/profile` | Get user profile | User |
| GET | `/api/admin/profile` | Get admin profile | Admin |

### Admin Analytics
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/admin/stats` | Get admin statistics | Admin |
| GET | `/api/admin/reservations` | Get all reservations | Admin |
| DELETE | `/api/admin/reservations/<int:id>` | Cancel reservation | Admin |

### Export
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/export/csv` | Request CSV export | User/Admin |
| GET | `/api/export/csv/<task_id>` | Download exported CSV | User/Admin |

## Project Structure

```
Project/
├── backend/
│   ├── app.py                 # Flask application entry point
│   ├── config.py              # Configuration settings
│   ├── models.py              # Database models
│   ├── extensions.py          # Flask extensions
│   ├── resources/             # API endpoints
│   ├── services/              # Business logic
│   ├── utils/                 # Utilities (mail, templates)
│   ├── worker/                # Celery tasks and config
│   └── instance/              # SQLite database
├── frontend/
│   ├── src/
│   │   ├── pages/            # Vue components
│   │   ├── router/           # Vue Router config
│   │   └── utils/            # API client
│   └── public/
└── README.md
```

## Scheduled Jobs

### Daily Reminder (6:00 PM daily)
Sends email reminders to users who haven't booked a spot today.

### Monthly Report (1st of every month, 10:00 AM)
Generates and emails comprehensive activity reports including:
- Total bookings
- Total spending
- Most used parking lot
- Booking history for the month

## Caching Strategy

The application uses Redis caching for:
- Parking lot data (5 min TTL)
- Spot availability (5 min TTL)
- User statistics (1 min TTL)
- Admin statistics (5 min TTL)

Cache is automatically invalidated on data modifications.

## Development Notes

- Frontend runs on port **5173**
- Backend API runs on port **5000**
- Redis runs on port **6379**
- MailHog SMTP on port **1025**, Web UI on **8025**

## License

[Add your license here]

## Contributors

[Add contributors here]
