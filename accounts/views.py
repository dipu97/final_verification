from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from .serializers import *

User = get_user_model()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegisterSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        link = f"http://dotnetorg.com/activate/{uid}/{token}/"
        send_mail("Activate your account", f"Click to activate: {link}", settings.EMAIL_HOST_USER, [user.email])

class ActivateView(generics.GenericAPIView):
    def get(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except Exception:
            return Response({"detail": "Invalid link"}, status=400)

        if default_token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            return Response({"detail": "Activated"})
        return Response({"detail": "Invalid token"}, status=400)

class LoginView(generics.GenericAPIView):
    def post(self, request):
        user = User.objects.filter(email=request.data.get('email')).first()
        if user and user.check_password(request.data.get('password')) and user.is_active:
            tokens = get_tokens_for_user(user)
            response = Response({"detail": "Login successful"})
            response.set_cookie(
                key='access',
                value=tokens['access'],
                httponly=True,
                samesite='Lax',
                secure=settings.SECURE_COOKIE,  # True in production
            )
            return response
        return Response({"detail": "Invalid credentials"}, status=400)


class LogoutView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        response = Response({"detail": "Logged out"})
        response.delete_cookie('access')
        response.delete_cookie('refresh')
        return response

class ForgotPasswordView(generics.GenericAPIView):
    serializer_class = ForgotPasswordSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email=serializer.validated_data['email']).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f"http://localhost:5173/reset-password/{uid}/{token}/"
            send_mail("Reset your password", f"Reset link: {link}", settings.EMAIL_HOST_USER, [user.email])
        return Response({"detail": "Email sent if exists"})

class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer

    def post(self, request, uidb64, token):
        data = request.data
        if data['password'] != data['confirm_password']:
            return Response({"detail": "Passwords do not match"}, status=400)
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except:
            return Response({"detail": "Invalid link"}, status=400)

        if default_token_generator.check_token(user, token):
            user.set_password(data['password'])
            user.save()
            return Response({"detail": "Password reset successful"})
        return Response({"detail": "Invalid token"}, status=400)

# Profile View
class ProfileView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)


    def put(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': 'Profile Updated Successfully'})

class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)



class AddressRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

# views.py
class PublicProfileView(RetrieveAPIView):
    queryset = CustomUser.objects.filter(is_active=True)
    serializer_class = UserProfileSerializer
    lookup_field = "u_name"
    permission_classes = [AllowAny]
