from rest_framework import serializers

class UserRegisterSerializer(serializers.Serializer):
    userID = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    role = serializers.ChoiceField(choices=["EMPLOYEE", "MANAGER", "SECURITYADMIN"], default="EMPLOYEE")
    department = serializers.CharField(required=False, allow_blank=True)

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
