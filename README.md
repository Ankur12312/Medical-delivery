# Prescription-Based Intelligent Medicine Delivery System

An AI-powered system that automates medicine ordering through prescription uploads, enabling users to upload prescriptions, automatically extract medicine details using OCR, and facilitate doorstep delivery with smart reminders.

## Features

### Core Functionality
- **AI-Powered OCR**: Automatic extraction of medicine information from prescription images
- **Smart Medicine Recognition**: Identifies medicine names, dosages, frequencies, and durations
- **User Authentication**: JWT-based secure authentication with role-based access control
- **Order Management**: Complete order lifecycle from prescription upload to delivery
- **Real-time Delivery Tracking**: Google Maps integration for live tracking
- **Medication Reminders**: Automated reminders using Celery scheduled tasks
- **Multi-channel Notifications**: Email, SMS, and push notification support
- **Pharmacy Network**: Find nearby pharmacies and compare delivery options

### User Roles
- **Patients**: Upload prescriptions, place orders, track deliveries, manage reminders
- **Pharmacies**: Manage inventory, process orders, update order status
- **Delivery Partners**: Update delivery location, mark orders as delivered
- **Admin**: System management and oversight

## Technology Stack

### Backend
- **Framework**: Flask (Python)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Cache/Queue**: Redis
- **Task Queue**: Celery
- **OCR Engine**: Tesseract + OpenCV
- **Authentication**: JWT with role-based access
- **Maps Integration**: Google Maps API

### Frontend
- **Framework**: React with TypeScript
- **UI Library**: Material-UI
- **State Management**: Redux Toolkit
- **Form Handling**: React Hook Form
- **HTTP Client**: Axios

### DevOps
- **Containerization**: Docker & Docker Compose
- **Web Server**: Nginx
- **Process Manager**: Gunicorn

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- Redis (optional, for reminders)
- Tesseract OCR
- Docker & Docker Compose (optional)

**Note**: SQLite is used by default for development, PostgreSQL configuration is available for production.

### Using Docker (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/yourusername/medicine-delivery-system.git
cd medicine-delivery-system
```

2. Copy environment file and configure:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Start all services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5001
- API Health Check: http://localhost:5001/api/health

### Manual Installation

#### Backend Setup

1. Clone the repository and navigate to project root:
```bash
git clone <repository-url>
cd medicine-delivery-system
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r backend/requirements.txt
```

4. Install Tesseract OCR:
```bash
# macOS
brew install tesseract redis

# Ubuntu/Debian
sudo apt-get update
sudo apt-get install tesseract-ocr redis-server

# Windows - Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

5. Setup environment variables:
```bash
# Copy the environment file
cp .env .env.local
# Edit .env with your configuration (database, API keys, etc.)
```

6. Initialize database (SQLite by default):
```bash
cd backend
python -c "
from app import create_app
from models import db
app = create_app()
with app.app_context():
    db.create_all()
    print('Database initialized successfully!')
"
```

7. Start Redis (optional, for reminders):
```bash
redis-server
```

8. Start Flask application:
```bash
cd backend
python app.py
```

The backend will be available at: **http://localhost:5001**

9. (Optional) Start Celery worker for background tasks:
```bash
# In a new terminal
cd backend
source ../venv/bin/activate
celery -A celery_app.celery_app worker --loglevel=info
```

#### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
# OR
yarn install
```

2. Start development server:
```bash
npm start
# OR
yarn start
```

The frontend will be available at: **http://localhost:3000**

### Quick Start Summary

After installation, to run the application:

1. **Start Backend** (Terminal 1):
```bash
cd backend
source ../venv/bin/activate
python app.py
```

2. **Start Frontend** (Terminal 2):
```bash
cd frontend
npm start
```

3. **Access Application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5001
   - Health Check: http://localhost:5001/api/health

## API Documentation

### Authentication Endpoints

- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/profile` - Get user profile
- `PUT /api/auth/profile` - Update profile
- `POST /api/auth/change-password` - Change password

### Prescription Endpoints

- `POST /api/prescriptions/upload` - Upload prescription image
- `GET /api/prescriptions` - Get user's prescriptions
- `GET /api/prescriptions/<id>` - Get prescription details

### Order Endpoints

- `POST /api/orders/create` - Create new order
- `GET /api/orders` - Get user's orders
- `GET /api/orders/<order_number>/track` - Track order

### Reminder Endpoints

- `POST /api/reminders` - Create medication reminder
- `GET /api/reminders` - Get user's reminders
- `DELETE /api/reminders/<id>` - Delete reminder

### Pharmacy Endpoints

- `GET /api/pharmacies/nearby` - Find nearby pharmacies

## Project Structure

```
medicine-delivery-system/
├── backend/
│   ├── app.py                 # Main Flask application with all routes
│   ├── auth.py                # Authentication blueprint
│   ├── models.py              # SQLAlchemy database models
│   ├── config.py              # Configuration settings
│   ├── ocr_module.py          # OCR processing with Tesseract
│   ├── delivery_tracker.py    # Delivery tracking services
│   ├── celery_app.py          # Celery background tasks
│   ├── requirements.txt       # Python dependencies
│   ├── uploads/               # File upload directory
│   └── medicine_delivery.db   # SQLite database (auto-created)
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── PatientDashboard.tsx    # Patient role dashboard
│   │   │   ├── PharmacyDashboard.tsx   # Pharmacy role dashboard
│   │   │   └── DeliveryDashboard.tsx   # Delivery partner dashboard
│   │   ├── pages/             # Main page components
│   │   │   └── Dashboard.tsx  # Role-based routing
│   │   ├── store/             # Redux store configuration
│   │   ├── types/             # TypeScript type definitions
│   │   └── utils/             # Utility functions
│   ├── public/                # Static assets
│   ├── package.json           # Node.js dependencies
│   ├── package-lock.json      # NPM lock file
│   ├── yarn.lock              # Yarn lock file
│   └── tsconfig.json          # TypeScript configuration
├── venv/                      # Python virtual environment
├── .env                       # Environment variables
├── docker-compose.yml         # Docker orchestration (optional)
└── README.md                  # This file
```

## Usage

### For Patients (Patient Dashboard)

1. **Register/Login**: Create an account with role selection
2. **Dashboard Overview**: View health score, prescription count, active orders, and reminders
3. **Upload Prescription**: Take a photo or upload prescription image (PNG, JPG, JPEG, PDF)
4. **AI Processing**: Automatic OCR extraction of medicine details
5. **Order Management**: Track orders in real-time with status updates
6. **Medication Reminders**: Set custom reminder schedules with notifications
7. **Find Pharmacies**: Discover nearby pharmacies for quick delivery
8. **Health Metrics**: Monitor medication adherence and health scores

**Patient Dashboard Features**:
- Total prescriptions uploaded
- Active orders with real-time tracking
- Active medication reminders
- Health adherence score with progress indicator
- Quick action cards for common tasks

### For Pharmacies (Pharmacy Dashboard)

1. **Register as Pharmacy**: Sign up with pharmacy role
2. **Inventory Management**: Add, update, and track medicine stock levels
3. **Order Processing**: Review and process incoming prescription orders
4. **Business Analytics**: View sales reports and performance metrics
5. **Delivery Coordination**: Assign orders to delivery partners
6. **Stock Alerts**: Monitor low inventory notifications

**Pharmacy Dashboard Features**:
- Pending orders requiring processing
- Orders completed today
- Total inventory items in stock
- Low stock alerts with restock notifications
- Recent orders table with status management
- Revenue tracking and analytics

### For Delivery Partners (Delivery Dashboard)

1. **Register as Delivery Partner**: Sign up for delivery services
2. **Online Status**: Toggle availability for new delivery assignments
3. **Accept Deliveries**: Pick up orders from pharmacy locations
4. **Route Optimization**: GPS navigation and route planning
5. **Real-time Updates**: Share location and update delivery status
6. **Earnings Tracking**: Monitor daily, weekly, and monthly earnings
7. **Performance Metrics**: Track completion rates and customer ratings

**Delivery Partner Dashboard Features**:
- Active deliveries with route navigation
- Completed deliveries today
- Total earnings with per-delivery breakdown
- Completion rate with performance indicators
- Online/offline status toggle
- Delivery history and customer feedback

## Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

### End-to-End Tests
```bash
npm run e2e
```

## Troubleshooting

### Common Issues and Solutions

#### Backend Issues

**Backend won't start:**
- Ensure Python virtual environment is activated: `source venv/bin/activate`
- Check if all dependencies are installed: `pip install -r backend/requirements.txt`
- Verify Python version: `python --version` (requires 3.8+)

**Database errors:**
- The database is auto-created using SQLite. If you encounter issues:
```bash
cd backend
python -c "from app import create_app; from models import db; app = create_app(); app.app_context().push(); db.drop_all(); db.create_all()"
```

**Port 5001 already in use:**
- Check what's using the port: `lsof -i :5001`
- Kill the process: `kill -9 <PID>`
- On macOS, AirPlay often uses port 5000. Our app uses 5001 to avoid conflicts.

**OCR not working:**
- Install Tesseract:
  - macOS: `brew install tesseract`
  - Ubuntu: `sudo apt-get install tesseract-ocr`
- Verify installation: `tesseract --version`

#### Frontend Issues

**Frontend won't start:**
- Check Node.js version: `node --version` (requires 16+)
- Clear node_modules and reinstall:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**Port 3000 already in use:**
- Check what's using the port: `lsof -i :3000`
- Kill the process or use a different port
- React will automatically prompt for an alternative port

**TypeScript compilation errors:**
- The project uses strict TypeScript. Common fixes:
- Clear TypeScript cache: `npx tsc --build --clean`
- Restart your development server

**Permission errors (macOS/Linux):**
- Fix npm permissions: `sudo chown -R $(whoami) ~/.npm`
- Or use yarn instead of npm

#### Role-Based Dashboard Issues

**All users see the same dashboard:**
- This has been fixed! Users now see role-specific dashboards:
  - Patients: Prescription upload, order tracking, reminders
  - Pharmacies: Inventory management, order processing
  - Delivery Partners: Delivery tracking, earnings

**Can't upload prescriptions:**
- Ensure the backend is running and accessible
- Check that file upload directory exists: `mkdir -p backend/uploads`
- Verify file types: Only PNG, JPG, JPEG, PDF files are allowed

### Development Tips

**Hot reloading not working:**
- Backend: Flask debug mode is enabled by default
- Frontend: React hot reloading should work automatically

**Database inspection:**
- SQLite browser: Use tools like DB Browser for SQLite
- Command line: `sqlite3 backend/medicine_delivery.db`

**API testing:**
- Use tools like Postman or curl to test endpoints
- Health check: `curl http://localhost:5001/api/health`

## Configuration

### Environment Variables

The `.env` file contains configuration for all services:

```bash
# Flask Configuration
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
FLASK_ENV=development

# Database Configuration
DATABASE_URL=sqlite:///medicine_delivery.db
# For PostgreSQL: DATABASE_URL=postgresql://user:password@localhost:5432/medicine_delivery

# Redis Configuration (optional)
REDIS_URL=redis://localhost:6379/0

# Google Maps API (for delivery tracking)
GOOGLE_MAPS_API_KEY=your-google-maps-api-key

# Email Configuration (for notifications)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# SMS Configuration (Twilio)
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
TWILIO_PHONE_NUMBER=+1234567890

# Push Notifications (FCM)
FCM_SERVER_KEY=your-fcm-server-key

# Frontend Configuration
REACT_APP_API_URL=http://localhost:5001/api
REACT_APP_GOOGLE_MAPS_KEY=your-google-maps-key
```

**Note**: You can start with the default values. The app will work with SQLite and without external APIs.

### OCR Configuration

The OCR module can be configured in `backend/ocr_module.py`:
- Adjust preprocessing parameters for better accuracy
- Modify medicine extraction patterns
- Add language support

## Deployment

### Production Deployment

1. Use production environment variables
2. Enable HTTPS with SSL certificates
3. Configure proper CORS settings
4. Set up monitoring and logging
5. Enable rate limiting
6. Configure backup strategy

### Scaling Considerations

- Use load balancer for multiple backend instances
- Implement database read replicas
- Use CDN for static assets
- Configure Redis clustering
- Implement caching strategies

## Security

- JWT-based authentication with refresh tokens
- Password hashing using bcrypt
- Input validation and sanitization
- SQL injection prevention with ORM
- XSS protection
- CORS configuration
- Rate limiting on API endpoints
- Secure file upload validation

## Future Enhancements

1. **Teleconsultation Integration**: Enable direct doctor consultation
2. **AI Drug-Interaction Alerts**: Warn about harmful medicine combinations
3. **Multilingual Support**: OCR for regional languages
4. **Predictive Analytics**: Demand forecasting for pharmacies
5. **Insurance Integration**: Direct billing to insurance providers
6. **Voice Prescriptions**: Voice-based medicine ordering
7. **Blockchain Integration**: Prescription authenticity verification
8. **IoT Integration**: Smart pill dispensers

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Tesseract OCR for prescription text extraction
- Google Maps API for delivery tracking
- Material-UI for frontend components
- Flask community for excellent documentation

## Support

For support, email support@medicinedelivery.com or create an issue in the repository.

## Authors

- **Ankur Srivastav** - Initial work - [2021mt70129]

## Dissertation Information

This project was developed as part of BITS ZG628T: Dissertation at BITS Pilani, Pilani Campus under the supervision of Naveen Sudha (LTIMINDTREE, Bengaluru).

---

**Note**: This is an academic project developed for educational purposes. Ensure compliance with local healthcare regulations before deploying in production.