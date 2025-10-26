# KYC/KYB Backend API - Comprehensive Documentation

## Overview

This is a **Flask-based REST API backend** for a **Know Your Customer (KYC) / Know Your Business (KYB) application**. It's designed as an MVP (Minimum Viable Product) that handles customer onboarding, document verification, and compliance workflows for both individual customers and businesses.

### What is KYC/KYB?

- **KYC (Know Your Customer)**: Process to verify individual customer identities
- **KYB (Know Your Business)**: Process to verify business entities and their beneficial owners
- **Purpose**: Compliance with anti-money laundering (AML) and counter-terrorism financing regulations

---

## Architecture Overview

### Technology Stack

- **Framework**: Flask 2.3.3 (Python web framework)
- **Database**: SQLite (development) with SQLAlchemy ORM
- **Database Migrations**: Flask-Migrate (Alembic)
- **Authentication**: Werkzeug password hashing
- **File Storage**: Local filesystem for document uploads
- **Configuration**: python-dotenv for environment variables

### Project Structure

```
kyc/
├── app/                    # Main application package
│   ├── __init__.py        # Flask app factory
│   ├── config.py          # Configuration settings
│   ├── extensions.py      # Database and migration setup
│   ├── api/               # API endpoints (Blueprints)
│   │   ├── auth.py        # Authentication endpoints
│   │   ├── users.py       # User management
│   │   ├── applications.py # KYC/KYB applications
│   │   ├── documents.py    # Document upload/management
│   │   ├── profiles.py    # Profile data management
│   │   └── admin.py       # Admin operations
│   ├── models/            # Database models
│   │   ├── user.py        # User accounts
│   │   ├── application.py # Main application entity
│   │   ├── profile.py     # Individual/Business profiles
│   │   ├── document.py    # Document records
│   │   ├── verification.py # External verification checks
│   │   └── admin.py       # Admin users & audit logs
│   ├── enums/             # Application constants
│   │   └── application_enums.py # Status types, document types
│   └── utils/             # Helper utilities
│       └── database_helpers.py # Base model class
├── instance/              # Database files
├── uploads/               # Document storage
├── migrations/            # Database migration files
└── run.py                 # Application entry point
```

---

## Database Schema & Models

### Core Entities & Relationships

#### 1. **User Model** (`users` table)

**Purpose**: Regular customers who apply for KYC/KYB verification

```python
# Key Fields:
- id (UUID, Primary Key)
- email (unique, indexed)
- password_hash (encrypted)
- is_active, is_verified (account status)
- last_login (activity tracking)
- created_at, updated_at (timestamps)

# Relationships:
- One-to-Many: applications (one user can have multiple applications)
```

#### 2. **Application Model** (`applications` table)

**Purpose**: Main KYC/KYB application container

```python
# Key Fields:
- id (UUID, Primary Key)
- user_id (Foreign Key to users)
- application_type (INDIVIDUAL or BUSINESS)
- status (DRAFT, SUBMITTED, UNDER_REVIEW, APPROVED, REJECTED)
- risk_level (LOW, MEDIUM, HIGH)
- submitted_data (JSON field for flexible form data)
- reviewed_by, reviewed_at, review_notes (admin review info)

# Relationships:
- Many-to-One: user
- One-to-Many: documents, verification_checks
- One-to-One: individual_profile OR business_profile
```

#### 3. **Profile Models**

**IndividualProfile** (`individual_profiles` table):

```python
# Personal Information:
- first_name, last_name, date_of_birth, nationality
- phone_number, address details
- occupation, employer, annual_income_range
- passport_number, national_id_number

# Relationships:
- Many-to-One: application
```

**BusinessProfile** (`business_profiles` table):

```python
# Business Information:
- business_name, legal_business_name
- business_registration_number, tax_identification_number
- incorporation_date, business_type, industry_sector
- business_address, financial information
- regulatory information (publicly traded, licenses)

# Relationships:
- Many-to-One: application
- One-to-Many: beneficial_owners, authorized_representatives
```

**BeneficialOwner** (`beneficial_owners` table):

```python
# Ownership Information:
- first_name, last_name, date_of_birth, nationality
- ownership_percentage (25%+ required by law)
- position_title, is_ultimate_beneficial_owner
- contact information, address

# Relationships:
- Many-to-One: business_profile
```

#### 4. **Document Model** (`documents` table)

**Purpose**: Track uploaded verification documents

```python
# File Information:
- application_id (Foreign Key)
- document_type (PASSPORT, UTILITY_BILL, BUSINESS_REGISTRATION, etc.)
- status (UPLOADED, PROCESSING, VERIFIED, REJECTED)
- original_filename, stored_filename, file_path
- file_size, mime_type

# AI Processing:
- is_processed, extracted_data (JSON), confidence_score
- reviewed_by, reviewed_at, review_notes

# Relationships:
- Many-to-One: application
```

#### 5. **VerificationCheck Model** (`verification_checks` table)

**Purpose**: External verification service integrations

```python
# Check Information:
- application_id (Foreign Key)
- check_type (identity, address, sanction, etc.)
- provider (Jumio, Onfido, etc.)
- status, result, confidence_score
- request_data, response_data (JSON)
- provider_check_id, provider_cost

# Relationships:
- Many-to-One: application
```

#### 6. **AdminUser Model** (`admin_users` table)

**Purpose**: Staff members who review applications

```python
# Admin Information:
- email, password_hash (separate from regular users)
- first_name, last_name
- role (reviewer, supervisor, admin)
- permissions (JSON), total_reviews
- last_login

# Relationships:
- One-to-Many: reviewed applications, audit_logs
```

#### 7. **AuditLog Model** (`audit_logs` table)

**Purpose**: Track all important system actions

```python
# Audit Information:
- user_id, admin_user_id (who performed action)
- action (created, updated, approved, etc.)
- resource_type, resource_id (what was changed)
- details (JSON), ip_address, user_agent

# Relationships:
- Many-to-One: user, admin_user
```

---

## API Endpoints

### Authentication (`/api/auth`)

- `POST /register` - Create new user account
- `POST /login` - User authentication

### User Management (`/api/users`)

- `GET /` - List all users
- `GET /<user_id>` - Get user details
- `PUT /<user_id>` - Update user information
- `PATCH /deactivate/<user_id>` - Deactivate user account
- `DELETE /<user_id>` - Delete user account

### Applications (`/api/applications`)

- `POST /` - Create new KYC/KYB application
- `GET /` - List all applications
- `GET /<application_id>` - Get application details
- `GET /user/<user_id>` - Get user's applications
- `PUT /<application_id>/submit` - Submit application for review
- `GET /<application_id>/complete` - Get complete application data

### Documents (`/api/documents`)

- `POST /upload` - Upload document (multipart/form-data)
- `GET /application/<application_id>` - Get application documents
- `DELETE /<document_id>` - Delete document

### Profiles (`/api/profiles`)

- `POST /<application_id>` - Create/update profile data
- `GET /<application_id>` - Get profile data

### Admin (`/api/admin`)

- `GET /applications/pending` - Get pending applications
- `PUT /applications/<application_id>/review` - Approve/reject application
- `GET /dashboard` - Get dashboard statistics

---

## Application Workflow

### 1. **User Registration & Login**

```
User registers → Account created → User logs in → Authentication successful
```

### 2. **Application Creation**

```
User creates application → Choose INDIVIDUAL or BUSINESS → Application in DRAFT status
```

### 3. **Profile Completion**

```
User fills profile form → Data stored in submitted_data JSON field → Profile marked complete
```

### 4. **Document Upload**

```
User uploads required documents → Files stored in uploads/ → Document records created
```

### 5. **Application Submission**

```
User submits application → Status changes to SUBMITTED → Ready for admin review
```

### 6. **Admin Review Process**

```
Admin reviews application → Approve or Reject → Status updated → Audit log created
```

---

## Security Features

### Password Security

- **Werkzeug password hashing** - Passwords never stored in plain text
- **Strong password validation** - Requires uppercase, lowercase, numbers, minimum 6 characters

### File Upload Security

- **File type validation** - Only allows PDF, PNG, JPG, JPEG, GIF, DOC, DOCX
- **Secure filename handling** - Prevents directory traversal attacks
- **File size limits** - Maximum 16MB per file
- **Unique filename generation** - UUID-based naming prevents conflicts

### Data Validation

- **Email format validation** - Regex-based email validation
- **Required field validation** - Different requirements for individual vs business profiles
- **Enum validation** - Strict validation of application types, statuses, document types

---

## Key Features

### 1. **Flexible Application Types**

- **Individual KYC**: Personal identity verification
- **Business KYB**: Corporate verification with beneficial ownership tracking

### 2. **Document Management**

- **Multiple document types** supported
- **File upload with validation**
- **Document status tracking**
- **AI processing integration ready** (extracted_data, confidence_score fields)

### 3. **Admin Dashboard**

- **Application review workflow**
- **Dashboard statistics**
- **Audit logging** for compliance

### 4. **Progress Tracking**

- **Completion percentage calculation**
- **Required document validation**
- **Status-based workflow**

### 5. **Compliance Features**

- **Beneficial ownership tracking** (25%+ ownership)
- **Audit trail** for all actions
- **Risk level assessment**
- **External verification integration ready**

---

## Getting Started

### Prerequisites

- Python 3.7+
- Virtual environment

### Installation

```bash
# Clone repository
cd kyc

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Initialize database
python run.py
```

### Running the Application

```bash
python run.py
# Server starts at http://localhost:5000
# Health check: http://localhost:5000/
```

---

## 🔧 Configuration

### Environment Variables

```bash
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///kyc_database.db
UPLOAD_FOLDER=uploads
```

### Database Configuration

- **Development**: SQLite (file-based)
- **Production**: Can be configured for PostgreSQL, MySQL, etc.
- **Migrations**: Flask-Migrate for schema changes

---

## API Usage Examples

### Register a User

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "MyPassword123"}'
```

### Create Application

```bash
curl -X POST http://localhost:5000/api/applications/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user-uuid", "application_type": "individual"}'
```

### Upload Document

```bash
curl -X POST http://localhost:5000/api/documents/upload \
  -F "application_id=app-uuid" \
  -F "document_type=passport" \
  -F "file=@passport.pdf"
```

---

## Interview Talking Points

### Technical Architecture

- **Flask Application Factory Pattern** - Modular, testable design
- **SQLAlchemy ORM** - Database abstraction with relationships
- **Blueprint Architecture** - Organized API endpoints
- **Database Migrations** - Version-controlled schema changes

### Business Logic

- **KYC/KYB Compliance** - Understanding of regulatory requirements
- **Document Verification Workflow** - File upload, validation, processing
- **Admin Review Process** - Approval/rejection workflow with audit trails
- **Risk Assessment** - Risk level categorization for compliance

### Security Considerations

- **Password Security** - Proper hashing and validation
- **File Upload Security** - Type validation, secure storage
- **Data Validation** - Input sanitization and validation
- **Audit Logging** - Compliance tracking

### Scalability Considerations

- **Database Design** - Normalized schema with proper relationships
- **File Storage** - Ready for cloud storage integration
- **External Integrations** - VerificationCheck model for third-party services
- **Configuration Management** - Environment-based configuration

---

## Future Enhancements

### Immediate Improvements

- **JWT Authentication** - Token-based authentication
- **Email Verification** - Account activation via email
- **File Compression** - Optimize storage usage
- **API Rate Limiting** - Prevent abuse

### Advanced Features

- **AI Document Processing** - OCR and data extraction
- **External Verification APIs** - Jumio, Onfido integration
- **Notification System** - Email/SMS notifications
- **Reporting Dashboard** - Advanced analytics
- **Multi-tenancy** - Support multiple organizations

### Production Readiness

- **Docker Containerization** - Easy deployment
- **PostgreSQL Migration** - Production database
- **Redis Caching** - Performance optimization
- **Load Balancing** - Horizontal scaling
- **Monitoring & Logging** - Production monitoring

---
