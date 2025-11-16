from database.models.mongoConnection import db

# Get an EMPLOYEE user instead
user = db['users'].find_one({'role': 'EMPLOYEE'})
print(f'Email: {user["email"]}')
print(f'Name: {user["firstName"]} {user["lastName"]}')
print(f'Role: {user["role"]}')
print(f'Department: {user["department"]}')
print(f'UserID: {user["userID"]}')