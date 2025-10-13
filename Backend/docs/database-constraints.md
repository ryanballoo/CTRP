# Database Setup and Constraints

## Required Unique Indexes

To prevent duplicate accounts and ensure data integrity, the following unique indexes must be created on the MongoDB collections:

### Users Collection

```javascript
// Create unique index for email field
db.users.createIndex({ "email": 1 }, { unique: true });

// Create unique index for username field  
db.users.createIndex({ "username": 1 }, { unique: true });
```

### Setup Commands

Run these commands in MongoDB shell or MongoDB Compass:

```bash
# Connect to your MongoDB instance
mongo "your-connection-string"

# Switch to your database
use your-database-name

# Create unique indexes
db.users.createIndex({ "email": 1 }, { unique: true });
db.users.createIndex({ "username": 1 }, { unique: true });

# Verify indexes were created
db.users.getIndexes();
```

## Rationale

- **Application-level validation**: The `AdminSignupSerializer` provides first-level validation for user experience
- **Database-level constraints**: Unique indexes provide final guardrail against race conditions
- **Graceful error handling**: Views catch duplicate key errors (E11000) and return user-friendly messages

## Error Handling

When MongoDB throws duplicate key errors (E11000), the application catches these and returns appropriate HTTP 400 responses with clear error messages.

## Migration Notes

If adding these constraints to an existing database:
1. First clean up any existing duplicates manually
2. Then create the unique indexes
3. Deploy the application code that relies on these constraints