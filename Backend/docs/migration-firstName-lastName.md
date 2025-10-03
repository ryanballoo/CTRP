# Database Migration Guide: firstName/lastName Implementation

## Overview

This document outlines the migration from single `fullName` field to separate `firstName` and `lastName` fields in the user management system.

## Schema Changes

### Before (Legacy Schema)
```json
{
  "userID": "USR-001",
  "email": "alice@company.com",
  "passwordHash": "argon2$...",
  "role": "SECURITYADMIN",
  "department": "Finance",
  "fullName": "Alice Smith",  // ← Legacy field
  "status": "ACTIVE",
  "lastLogin": null,
  "accountCreation": "2025-10-01T...",
  "individualRisk": 12.5
}
```

### After (New Schema)
```json
{
  "userID": "USR-001", 
  "email": "alice@company.com",
  "passwordHash": "argon2$...",
  "role": "SECURITYADMIN",
  "department": "Finance",
  "firstName": "Alice",     // ← New field
  "lastName": "Smith",      // ← New field
  "status": "ACTIVE",
  "lastLogin": null,
  "accountCreation": "2025-10-01T...",
  "individualRisk": 12.5
}
```

## Migration Strategy

### Option 1: Automated Migration Script (Recommended)

For existing users with `fullName` field, run this MongoDB migration script:

```javascript
// Migration script to split fullName into firstName and lastName
db.users.find({fullName: {$exists: true}}).forEach(function(user) {
  var nameParts = user.fullName.trim().split(' ');
  var firstName = nameParts[0] || '';
  var lastName = nameParts.slice(1).join(' ') || '';
  
  db.users.updateOne(
    {_id: user._id},
    {
      $set: {
        firstName: firstName,
        lastName: lastName
      },
      $unset: {
        fullName: ""
      }
    }
  );
});

// Verify migration
db.users.find({
  $or: [
    {firstName: {$exists: false}},
    {lastName: {$exists: false}}
  ]
}).count();
```

### Option 2: Gradual Migration

Leave existing users as-is and populate firstName/lastName during:
- Next user profile update
- Password reset process
- Manual admin intervention

### Option 3: Manual Data Entry

For organizations with few users, manually update each user record:

```javascript
// Update individual user
db.users.updateOne(
  {userID: "USR-001"},
  {
    $set: {
      firstName: "Alice",
      lastName: "Smith"
    },
    $unset: {
      fullName: ""
    }
  }
);
```

## Application Code Changes

### Backend Changes ✅ COMPLETED
- [x] Updated `AdminSignupSerializer` to use `adminFirstName` and `adminLastName`
- [x] Modified `create_user()` function to accept firstName/lastName parameters
- [x] Updated MongoDB schema validator to include firstName/lastName fields
- [x] Refactored `admin_signup` view to store separate name fields
- [x] Updated `import_employees` CSV logic for firstName/lastName parsing
- [x] Modified API responses to include firstName/lastName data

### Frontend Changes ✅ COMPLETED
- [x] Split "Full Name" input into separate "First Name" and "Last Name" fields
- [x] Updated form data transformation in SignUp.jsx
- [x] Modified Step3AdminSetup component with separate input fields
- [x] Updated Step4Review component to display concatenated name

### CSV Import Changes ✅ COMPLETED
- [x] Changed required headers from `fullName` to `firstName,lastName`
- [x] Updated username auto-generation to use `emp_firstname.lastname` format
- [x] Modified validation to check both firstName and lastName fields
- [x] Updated response data to include separate name fields

## Validation Rules

### firstName Field
- Required: Yes (minimum 1 character)
- Maximum: 100 characters
- Allowed characters: Letters, spaces, hyphens, apostrophes
- Auto-capitalization: Applied (Title case)

### lastName Field  
- Required: Yes (minimum 1 character)
- Maximum: 100 characters
- Allowed characters: Letters, spaces, hyphens, apostrophes
- Auto-capitalization: Applied (Title case)

## Rollback Plan

If migration needs to be rolled back:

```javascript
// Rollback script: combine firstName and lastName back to fullName
db.users.find({
  firstName: {$exists: true},
  lastName: {$exists: true}
}).forEach(function(user) {
  var fullName = (user.firstName + ' ' + user.lastName).trim();
  
  db.users.updateOne(
    {_id: user._id},
    {
      $set: {
        fullName: fullName
      },
      $unset: {
        firstName: "",
        lastName: ""
      }
    }
  );
});
```

## Testing Checklist

### API Endpoint Testing
- [ ] Admin signup with firstName/lastName works correctly
- [ ] CSV import processes firstName/lastName from updated CSV format
- [ ] API responses include firstName and lastName fields
- [ ] Username generation uses firstname.lastname format for employees

### Frontend Testing
- [ ] Signup form displays separate First Name and Last Name fields
- [ ] Form validation works for both name fields
- [ ] Review step shows concatenated name correctly
- [ ] Form submission sends adminFirstName and adminLastName

### Database Testing
- [ ] New users are created with firstName and lastName fields
- [ ] Existing users maintain data integrity during migration
- [ ] Schema validation accepts firstName and lastName fields
- [ ] Unique indexes still work properly

## Deployment Steps

1. **Backup Database**
   ```bash
   mongodump --db your-database-name --out backup-$(date +%Y%m%d)
   ```

2. **Deploy Backend Code**
   - Deploy updated models, serializers, and views
   - Verify API endpoints work with new schema

3. **Run Migration Script**
   - Execute chosen migration strategy
   - Verify data integrity

4. **Deploy Frontend Code**
   - Update signup form components
   - Test complete user registration flow

5. **Update Documentation**
   - API documentation with new field requirements
   - CSV import format documentation
   - User guides for admin interfaces

## Monitoring & Validation

After deployment, monitor:
- New user registrations complete successfully
- CSV imports process without errors
- No missing firstName/lastName data in new accounts
- API responses include all expected fields
- Frontend forms display and function correctly

## Support Considerations

- Update user training materials for CSV import format changes
- Notify admins about new CSV header requirements
- Prepare support documentation for any migration issues
- Consider user communication about profile updates if using gradual migration