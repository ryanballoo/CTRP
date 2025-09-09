# Backend/users/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserRegistrationSerializer, UserLoginSerializer
from argon2 import PasswordHasher
import jwt
import datetime
import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables
load_dotenv()
MONGO_URI = os.getenv('MONGO_URI')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME')
DJANGO_SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')

# Initialize MongoDB client
client = MongoClient(MONGO_URI)
db = client[MONGO_DB_NAME]
users_collection = db['users']

# Initialize Argon2 hasher
ph = PasswordHasher()

@api_view(['POST'])
def register_user(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user_data = serializer.validated_data

        # Check if user already exists
        if users_collection.find_one({"username": user_data['username']}):
            return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

        # Hash the password using Argon2
        hashed_password = ph.hash(user_data['password'])

        # Prepare document for MongoDB
        user_document = {
            "username": user_data['username'],
            "email": user_data['email'],
            "password": hashed_password,  # Store the hashed password
            "role": user_data['role'],
            "created_at": datetime.datetime.utcnow()
        }

        # Insert into MongoDB
        result = users_collection.insert_one(user_document)

        # Return success response (excluding the password)
        user_data.pop('password')  # Remove password from response
        user_data['id'] = str(result.inserted_id)

        return Response({
            "message": "User registered successfully",
            "user": user_data
        }, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def login_user(request):
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        # Find user in MongoDB
        user = users_collection.find_one({"username": username})
        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            # Verify the password with Argon2
            ph.verify(user['password'], password)
            
            # Password is correct, generate JWT
            payload = {
                'user_id': str(user['_id']),
                'username': user['username'],
                'role': user['role'],
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)  # Token expires in 1 hour
            }
            token = jwt.encode(payload, DJANGO_SECRET_KEY, algorithm='HS256')

            return Response({
                'token': token,
                'user': {
                    'id': str(user['_id']),
                    'username': user['username'],
                    'role': user['role']
                }
            })

        except Exception:
            # Verification failed
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)