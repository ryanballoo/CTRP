# User Management API Documentation

## Overview

The CTRP (Cybersecurity Training and Risk Platform) user management system supports two distinct user creation flows:

1. **Admin Account Creation**: Via survey-based signup with risk assessment
2. **Employee Account Creation**: Via CSV import by authorized admins

## Database Schema Changes

### User Collection Schema (Updated)

Users now support separate firstName and lastName fields:

```json
{
  "_id": ObjectId("..."),
  "userID": "USR-A1B2C3D4E5F6",
  "email": "alice.smith@company.com",
  "passwordHash": "argon2$...",
  "role": "SECURITYADMIN",
  "department": "Finance",
  "firstName": "Alice",
  "lastName": "Smith", 
  "status": "ACTIVE",
  "lastLogin": null,
  "accountCreation": ISODate("2025-10-02T..."),
  "individualRisk": 12.5
}
```

**Migration Notes:**
- Existing users with only legacy data will have empty firstName/lastName fields
- These can be populated manually or during next user profile update
- All new accounts (admin and employee) will include firstName and lastName

## Authentication Endpoints

### POST /api/users/login
Authenticate existing users and obtain JWT tokens.

**Request:**
```json
{
  "email": "admin@company.com",
  "password": "SecurePass123!"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "userID": "USR-A1B2C3D4E5F6",
  "role": "SECURITYADMIN"
}
```

### GET /api/users/me
Get current authenticated user information.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "userID": "USR-A1B2C3D4E5F6",
  "role": "SECURITYADMIN"
}
```

## Admin Account Management

### POST /api/users/admin-signup
**The ONLY way to create admin accounts.** Includes comprehensive survey and risk assessment.

**Access:** Public (no authentication required)

**Features:**
- Creates SECURITYADMIN account with survey-based risk assessment
- Processes comprehensive security survey responses
- Computes initial company risk score using ML-based algorithm
- Generates JWT token for immediate authentication

**Request:**
```json
{
  "organizationName": "Acme Corp",
  "industryType": "Financial Services",
  "numberOfEmployees": 250,
  "location": "New York, NY",
  "mfaUsage": "Yes",
  "trainingFrequency": "Quarterly",
  "dedicatedSecurityTeam": "Yes",
  "securityTools": ["firewall", "antivirus", "siem"],
  "incidentLast12Months": "No",
  "adminFirstName": "John",
  "adminLastName": "Smith",
  "adminEmail": "john.smith@acmecorp.com",
  "username": "jsmith_admin",
  "password": "SecurePass123!",
  "confirmPassword": "SecurePass123!"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Admin account created successfully",
  "user": {
    "userID": "USR-A1B2C3D4E5F6",
    "email": "john.smith@acmecorp.com",
    "username": "jsmith_admin",
    "firstName": "John",
    "lastName": "Smith",
    "role": "SECURITYADMIN",
    "organization": "Acme Corp",
    "department": "Acme Corp - Security"
  },
  "risk_assessment": {
    "risk_score": 75,
    "risk_level": "MEDIUM",
    "risk_factors": {...},
    "recommendations": [...]
  },
  "authentication": {
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "expires_in": "7 days"
  }
}
```

## Employee Account Management

### POST /api/users/import-employees
**The ONLY way to create employee accounts.** Bulk CSV import restricted to admins.

**Access:** Requires SECURITYADMIN authentication
**Headers:** 
- `Authorization: Bearer <admin_token>`
- `Content-Type: multipart/form-data`

**Features:**
- Validates email and username uniqueness
- Auto-generates secure passwords when not provided
- Creates accounts with role=EMPLOYEE and baseline risk (0.0)
- Provides detailed success/error reporting

**CSV Format:**
```csv
firstName,lastName,email,department,username,password
Jane,Doe,jane.doe@acmecorp.com,Engineering,,
Bob,Smith,bob.smith@acmecorp.com,Marketing,bsmith,MyPass123!
Alice,Johnson,alice.johnson@acmecorp.com,HR,,
```

**Required Headers:** `firstName`, `lastName`, `email`, `department`
**Optional Headers:** `username` (auto-generated as emp_firstname.lastname if empty), `password` (auto-generated if empty)

**Request:**
```
POST /api/users/import-employees
Content-Type: multipart/form-data

file: [CSV file upload]
```

**Response:**
```json
{
  "success": true,
  "message": "Employee import completed",
  "summary": {
    "total_processed": 3,
    "employees_created": 2,
    "errors_count": 1
  },
  "created_employees": [
    {
      "userID": "USR-E1F2G3H4I5J6",
      "email": "jane.doe@acmecorp.com",
      "username": "emp_jane.doe",
      "firstName": "Jane",
      "lastName": "Doe",
      "department": "Engineering",
      "generatedPassword": "Kx9#mP2@qR7!"
    }
  ],
  "errors": [
    "Row 3: Email alice.johnson@acmecorp.com already exists"
  ]
}
```

## Business Rules

### Admin Account Creation
- ✅ **MUST** use `/api/users/admin-signup` endpoint
- ✅ **MUST** include comprehensive security survey
- ✅ **MUST** trigger initial risk assessment
- ✅ Role automatically set to `SECURITYADMIN`
- ❌ **NO** alternative registration methods allowed

### Employee Account Creation  
- ✅ **MUST** use `/api/users/import-employees` endpoint
- ✅ **MUST** be performed by authenticated SECURITYADMIN
- ✅ **MUST** provide CSV with required employee data
- ✅ Role automatically set to `EMPLOYEE`
- ✅ Baseline risk score set to `0.0`
- ❌ **NO** self-registration allowed
- ❌ **NO** public endpoints for employee creation

### Security Features
- All passwords securely hashed using Argon2
- JWT tokens for session management (7-day expiration)
- Database unique indexes prevent duplicate accounts
- Comprehensive input validation and sanitization
- Role-based access control for sensitive operations

## Error Handling

### Common Error Responses

**400 Bad Request - Validation Failed:**
```json
{
  "error": "Validation failed",
  "details": {
    "email": ["This email is already registered"],
    "password": ["Password must contain uppercase, lowercase, and number"]
  }
}
```

**403 Forbidden - Insufficient Permissions:**
```json
{
  "error": "Insufficient permissions", 
  "message": "Only SECURITYADMIN users can import employee accounts"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Internal server error",
  "message": "An unexpected error occurred during signup"
}
```

## Database Collections

### users
- Primary user accounts (both admin and employee)
- Unique indexes on `email` and `username`
- Fields: userID, email, passwordHash, role, department, individualRisk, status

### survey_responses  
- Admin signup survey data (linked to users via userID)
- Used for initial risk assessment calculation

### risk_scores
- Risk assessment results (linked to users via userID)
- Tracks risk evolution over time