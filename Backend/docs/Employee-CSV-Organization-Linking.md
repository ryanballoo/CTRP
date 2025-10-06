# Employee CSV Organization Linking

## Overview

The CSV employee import system has been enhanced to automatically associate each imported employee with the admin's organization and track who created each account.

## New Linking Logic

When an admin uploads a CSV file to import employees:

1. **Organization Lookup**: System fetches the admin's organization from `survey_responses` collection using the admin's `userID`
2. **Validation**: Ensures the admin has an associated organization before proceeding
3. **Employee Creation**: Each new employee record includes organization linkage fields
4. **Tracking**: Records which admin created each employee account

## Updated Employee Record Structure

Each imported employee now includes these additional fields:

```json
{
  "userID": "USR-ABC123456789",
  "email": "john.doe@company.com", 
  "username": "john.doe",
  "firstName": "John",
  "lastName": "Doe",
  "department": "IT",
  "role": "EMPLOYEE",
  "status": "ACTIVE",
  "individualRisk": 0.0,
  "accountCreation": "2025-10-06T14:30:00Z",
  "lastLogin": null,
  // 🔗 New organization linking fields
  "organizationID": "ORG-A1B2C3D4E5",             // Unique organization identifier
  "createdByAdmin": "USR-7D377A2E370C"           // Admin's userID
}
```

## Username Generation Update

- **Previous**: `emp_firstname.lastname` (e.g., "emp_john.doe") 
- **New**: `firstname.lastname` (e.g., "john.doe")

This provides cleaner, more professional usernames for employees.

## API Response Example

After successful CSV upload:

```json
{
  "success": true,
  "message": "Employee import completed",
  "summary": {
    "total_processed": 4,
    "employees_created": 4,
    "errors_count": 0
  },
  "created_employees": [
    {
      "userID": "USR-ABC123456789",
      "email": "john.doe@company.com",
      "username": "john.doe",
      "firstName": "John",
      "lastName": "Doe", 
      "department": "IT",
      "generatedPassword": "X8k$m9Pq2@vL"
    }
  ],
  "errors": []
}
```

## Error Handling

### Missing Organization
If admin has no associated organization:

```json
{
  "error": "Organization not found",
  "message": "The admin uploading this file has no associated organization. Please complete the admin signup process first."
}
```

### Organization Lookup Failure
If organization query fails:

```json
{
  "error": "Organization lookup failed", 
  "message": "Unable to verify organization association. Please contact support."
}
```

## Database Collections Involved

1. **users**: Stores both admins and employees with new organization fields
2. **survey_responses**: Contains organization details linked to admin accounts via `userID`

## Backward Compatibility

- All existing CSV import functionality preserved
- Existing employee records unaffected (gradual migration approach)
- Same CSV format requirements (firstName, lastName, email, department)
- Same optional fields (username, password)
- Same validation and error handling
- Same credential download functionality

## Security Considerations

- Only authenticated SECURITYADMIN users can import employees
- Organization association is mandatory - no partial imports allowed
- All passwords remain securely hashed
- Admin tracking enables audit trails for employee account creation