"""Application constants"""

# User roles
class UserRoles:
    CLIENT = 1
    FREELANCER = 2
    ADMIN = 3

# Message types
class MessageTypes:
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    CARD = "card"

# Card types
class CardTypes:
    JOB_OFFER = "job_offer"
    PROPOSAL = "proposal"
    CONTRACT = "contract"
    INVOICE = "invoice"

# Payment statuses
class PaymentStatuses:
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

# Payment types
class PaymentTypes:
    PAYMENT = "payment"
    TRANSFER = "transfer"
    REFUND = "refund"
    WITHDRAWAL = "withdrawal"

# File upload limits
class FileUploadLimits:
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB
    MAX_MULTIPLE_FILES = 5
    MAX_TOTAL_SIZE = 50 * 1024 * 1024  # 50MB

# Allowed file types
ALLOWED_IMAGE_TYPES = [
    'image/jpeg',
    'image/png',
    'image/gif',
    'image/webp'
]

ALLOWED_DOCUMENT_TYPES = [
    'application/pdf',
    'text/plain',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
]

ALLOWED_FILE_TYPES = ALLOWED_IMAGE_TYPES + ALLOWED_DOCUMENT_TYPES

# API rate limits
class RateLimits:
    AUTH_ATTEMPTS = 5  # per 15 minutes
    FILE_UPLOADS = 10  # per hour
    MESSAGE_SENDS = 100  # per hour
    API_CALLS = 1000  # per hour

# Error codes
class ErrorCodes:
    VALIDATION_ERROR = "VALIDATION_ERROR"
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED"
    AUTHORIZATION_FAILED = "AUTHORIZATION_FAILED"
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    DUPLICATE_RESOURCE = "DUPLICATE_RESOURCE"
    PAYMENT_FAILED = "PAYMENT_FAILED"
    FILE_UPLOAD_FAILED = "FILE_UPLOAD_FAILED"
    EXTERNAL_SERVICE_ERROR = "EXTERNAL_SERVICE_ERROR"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"

# Success messages
class SuccessMessages:
    USER_REGISTERED = "User registered successfully"
    USER_LOGGED_IN = "User logged in successfully"
    EMAIL_VERIFIED = "Email verified successfully"
    PASSWORD_CHANGED = "Password changed successfully"
    PROFILE_UPDATED = "Profile updated successfully"
    MESSAGE_SENT = "Message sent successfully"
    PAYMENT_PROCESSED = "Payment processed successfully"
    FILE_UPLOADED = "File uploaded successfully"
    FILE_DELETED = "File deleted successfully"

# Error messages
class ErrorMessages:
    INVALID_CREDENTIALS = "Invalid email or password"
    EMAIL_NOT_VERIFIED = "Please verify your email before logging in"
    USER_NOT_FOUND = "User not found"
    EMAIL_ALREADY_EXISTS = "User with this email already exists"
    USERNAME_TAKEN = "Username already taken"
    WEAK_PASSWORD = "Password must be at least 8 characters long"
    INVALID_TOKEN = "Invalid or expired token"
    UNAUTHORIZED_ACCESS = "Unauthorized access"
    FORBIDDEN_ACCESS = "Access forbidden"
    VALIDATION_FAILED = "Validation failed"
    PAYMENT_FAILED = "Payment processing failed"
    FILE_TOO_LARGE = "File size exceeds limit"
    INVALID_FILE_TYPE = "File type not allowed"
    UPLOAD_FAILED = "File upload failed"
    MESSAGE_FAILED = "Failed to send message"
    INTERNAL_ERROR = "Internal server error"