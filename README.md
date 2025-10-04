# Zeework Python Backend

A professional FastAPI-based backend that replicates all functionality from the Node.js Zeework backend with the same endpoints, services, and architecture.

## Features

- **FastAPI Framework**: High-performance async Python web framework
- **JWT Authentication**: Secure token-based authentication with role-based access
- **MongoDB Integration**: Async MongoDB operations with Motor
- **Redis Caching**: Session management and caching
- **Socket.IO**: Real-time chat and notifications
- **AWS Integration**: S3 file uploads and SES email services
- **Stripe Payments**: Complete payment processing and connected accounts
- **Professional Architecture**: Clean separation of concerns with services, models, and endpoints

## Project Structure

```
app/
├── api/v1/
│   ├── endpoints/         # API route handlers
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── payment.py    # Payment endpoints
│   │   ├── message.py    # Messaging endpoints
│   │   ├── user.py       # User management endpoints
│   │   └── upload.py     # File upload endpoints
│   └── api.py            # API router configuration
├── core/
│   ├── config.py         # Application configuration
│   ├── database.py       # MongoDB connection
│   ├── redis_client.py   # Redis connection
│   ├── security.py       # JWT and password handling
│   └── logging.py        # Logging configuration
├── models/
│   ├── base.py           # Base model with common operations
│   ├── user.py           # User model
│   ├── message.py        # Message model
│   ├── payment.py        # Payment models
│   └── socket.py         # Socket connection model
├── schemas/
│   ├── auth.py           # Authentication schemas
│   ├── payment.py        # Payment schemas
│   └── message.py        # Message schemas
├── services/
│   ├── aws_service.py    # AWS S3 and SES integration
│   └── stripe_service.py # Stripe payment integration
├── socket/
│   ├── manager.py        # Socket.IO connection manager
│   └── handlers/         # Socket event handlers
│       ├── chat.py       # Chat message handlers
│       └── notifications.py # Notification handlers
├── middleware/
│   └── current_week.py   # UTC date middleware
├── utils/
│   ├── responses.py      # Standard API responses
│   └── constants.py      # Application constants
└── main.py              # FastAPI application entry point
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Setup

Copy `.env.example` to `.env` and configure your environment variables:

```bash
cp .env.example .env
```

Required environment variables:
- `MONGODB_URL`: MongoDB connection string
- `REDIS_URL`: Redis connection string
- `JWT_SECRET_KEY`: Secret key for JWT tokens
- `AWS_ACCESS_KEY_ID` & `AWS_SECRET_ACCESS_KEY`: AWS credentials
- `AWS_BUCKET_NAME`: S3 bucket name
- `STRIPE_SECRET_KEY`: Stripe secret key

### 3. Run the Application

```bash
# Development mode
uvicorn app.main:socket_app --reload --host 0.0.0.0 --port 8000

# Production mode
python app/main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, you can access:
- **Interactive API Docs**: `http://localhost:8000/docs`
- **ReDoc Documentation**: `http://localhost:8000/redoc`

## API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - User registration
- `POST /login` - User login
- `POST /verify-email` - Email verification
- `POST /resend-verification` - Resend verification email
- `POST /change-password` - Change password
- `GET /me` - Get current user info

### Users (`/api/v1/user`)
- `GET /profile` - Get user profile
- `GET /{user_id}` - Get user by ID
- `PUT /profile` - Update profile
- `GET /search/freelancers` - Search freelancers
- `GET /list/all` - Get user list

### Messages (`/api/v1/message`)
- `POST /send` - Send message
- `POST /send-card` - Send card message
- `POST /mark-read` - Mark message as read
- `GET /conversation/{user_id}` - Get conversation
- `GET /conversations` - Get all conversations

### Payments (`/api/v1/payment`)
- `POST /create-payment-intent` - Create payment intent
- `POST /save-payment-method` - Save payment method
- `GET /payment-methods` - Get payment methods
- `POST /create-connected-account` - Create connected account
- `POST /transfer` - Transfer money
- `GET /balance` - Get user balance
- `GET /transactions` - Get payment history

### File Upload (`/api/v1/upload`)
- `POST /file` - Upload single file
- `POST /files` - Upload multiple files
- `POST /image` - Upload image
- `DELETE /file` - Delete file

## Socket.IO Events

### Client → Server
- `connect` - Connection with authentication
- `chat_message` - Send chat message
- `card_message` - Send card message
- `message_read` - Mark message as read
- `join_room` - Join room
- `leave_room` - Leave room

### Server → Client
- `new_message` - New message received
- `new_card_message` - New card message received
- `message_read_update` - Message read confirmation
- `notification` - General notifications

## Database Models

### User Model
- Authentication and profile information
- Role-based access (Client, Freelancer, Admin)
- Skills, location, and professional details

### Message Model
- Text and card messages
- Conversation management
- Read status tracking

### Payment Model
- Payment transactions
- User balances
- Transfer records

### Socket Model
- Active connection tracking
- User-socket mapping

## Services Integration

### AWS Services
- **S3**: File uploads with automatic URL generation
- **SES**: Email notifications and verification

### Stripe Integration
- Payment processing
- Connected accounts for freelancers
- Transfers and balance management

### Redis
- Session management
- Real-time data caching
- Socket connection state

## Security Features

- JWT token authentication
- Password hashing with bcrypt
- Role-based access control
- File type and size validation
- SQL injection prevention
- CORS configuration

## Development

### Adding New Endpoints
1. Create schema in `app/schemas/`
2. Add model methods in `app/models/`
3. Create endpoint in `app/api/v1/endpoints/`
4. Register router in `app/api/v1/api.py`

### Adding New Services
1. Create service in `app/services/`
2. Add configuration in `app/core/config.py`
3. Import and use in endpoints

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app tests/
```

## Deployment

The application is production-ready and can be deployed using:
- Docker containers
- Cloud platforms (AWS, GCP, Azure)
- Traditional VPS with reverse proxy

## License

This project maintains the same license and terms as the original Node.js implementation.