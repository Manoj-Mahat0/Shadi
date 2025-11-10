# BE Shadi Backend

A comprehensive matrimonial platform backend built with Python, FastAPI, and SQLAlchemy.

## Features Implemented

### Authentication & User Management
- User registration with email/phone verification
- JWT-based authentication with access and refresh tokens
- OTP generation and verification for phone numbers
- Age validation based on gender requirements

### Profile Management
- Complete profile creation with personal, professional, and family details
- Photo upload and management
- Profile completion tracking
- Privacy settings

### Match Discovery
- Profile liking system with match detection
- Match list retrieval with pagination
- Match detail views with chat history
- Unmatch functionality

### Chat System
- Real-time messaging between matched users
- Conversation history with pagination
- Message content validation
- Typing indicators
- Chat timer functionality

### Meeting Scheduling
- Meeting requests between matched users
- Accept/reject/counter meeting proposals
- Meeting rescheduling
- Meeting cancellation
- Meeting history

### Family Inquiry & Meeting System
- Family inquiry management
- Family meeting scheduling
- Family meeting execution

### Muhurat Selection
- Auspicious timing calculation for events
- Muhurat selection and management

### Wedding Services
- Wedding planning tools
- Vendor management
- Checklist tracking

### Subscription & Payment System
- Multiple subscription tiers (Basic, Premium, Elite)
- Razorpay payment integration
- Subscription management
- Transaction history
- Refund processing

### Notification System
- Real-time notifications for all major events
- Notification types: matches, messages, meetings, subscriptions
- Notification preferences
- Batch notification delivery

### Admin Dashboard
- User management
- Report generation
- Analytics dashboard
- System monitoring

### Security Features
- JWT token-based authentication
- Password hashing with bcrypt
- Input validation and sanitization
- Rate limiting
- Security headers

## Tech Stack

- **Framework**: FastAPI
- **Language**: Python 3.9+
- **Database**: SQLAlchemy ORM with MySQL/SQLite
- **Authentication**: JWT (PyJWT)
- **Payment Processing**: Razorpay
- **Validation**: Pydantic
- **Testing**: pytest

## API Endpoints

All API endpoints are organized by domain:

- **Authentication**: `/api/v1/auth/`
- **Profiles**: `/api/v1/profiles/`
- **Matches**: `/api/v1/` (matches, discovery)
- **Chat**: `/api/v1/` (chats, messages)
- **Meetings**: `/api/v1/` (meetings, meeting execution)
- **Family**: `/api/v1/` (family inquiries, family meetings)
- **Muhurat**: `/api/v1/` (muhurat selection)
- **Wedding**: `/api/v1/` (wedding services)
- **Subscription**: `/api/v1/` (subscriptions, payments)
- **Notifications**: `/api/v1/` (notifications)
- **Admin**: `/api/v1/` (admin dashboard)
- **Security**: `/api/v1/` (security features)

## Database Schema

The application uses a relational database with the following main entities:

- **Users**: Core user information and authentication
- **Profiles**: Detailed user profiles with personal, professional, and family information
- **Matches**: Match relationships between users
- **Chats**: Conversation threads between matched users
- **Messages**: Individual messages within chats
- **Meetings**: Scheduled meetings between users
- **Family**: Family information and inquiries
- **Photos**: User profile photos
- **Subscriptions**: User subscription information
- **Payments**: Payment transactions
- **Notifications**: User notifications
- **Wedding**: Wedding planning information

## Setup Instructions

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:
   ```bash
   # On Windows
   .\venv\Scripts\Activate.ps1
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   # Create .env file with database and API keys
   DATABASE_URL=sqlite:///./test.db
   JWT_SECRET_KEY=your_secret_key
   RAZORPAY_KEY_ID=your_razorpay_key_id
   RAZORPAY_SECRET=your_razorpay_secret
   ```

5. Initialize the database:
   ```bash
   python create_tables.py
   ```

6. Run the application:
   ```bash
   python run_api.py
   ```

## API Documentation

Once the server is running, API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing

Run tests with:
```bash
python -m pytest
```

## Frontend Integration

The backend is designed to work with the accompanying Next.js frontend application located in the `frontend-app` directory.

## License

This project is proprietary and confidential. All rights reserved.