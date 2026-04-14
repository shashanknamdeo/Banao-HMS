from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from .serializers import UserSerializer, RegisterSerializer
from shared.responses import success_response, error_response
from shared.authentication import CsrfExemptSessionAuthentication

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = [CsrfExemptSessionAuthentication]
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return success_response(
                data=UserSerializer(user).data,
                message="Registration successful",
                status_code=status.HTTP_201_CREATED
            )
        return error_response(data=serializer.errors)

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = [CsrfExemptSessionAuthentication]
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        # authenticate() will check the USERNAME_FIELD, which we set to 'email'
        user = authenticate(request, username=email, password=password)
        
        if user:
            django_login(request, user)
            return success_response(
                data=UserSerializer(user).data,
                message="Login successful"
            )
        return error_response(message="Invalid credentials", status_code=status.HTTP_401_UNAUTHORIZED)

class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]
    def post(self, request):
        django_logout(request)
        return success_response(message="Logged out successfully")

class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        return success_response(data=UserSerializer(request.user).data)
