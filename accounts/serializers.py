from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Address
CustomUser=get_user_model()
class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = '__all__'
        read_only_fields = ['user']
class UserRegisterSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['first_name','last_name','email','password', 'password2']

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError("Passwords must match.")
        return data

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
        )
        return user
class UserProfileSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    addresses = AddressSerializer( many=True, read_only=True)

    class Meta:
        model = CustomUser
        fields = [ 'email', 'first_name','last_name', 'password', 'profile_image','addresses','phone','bio','company','facebook','instagram','youtube','twitter','linkedin','github','job_title','location',]

    def update(self, instance, validated_data):
        if password := validated_data.pop('password', None):
            instance.set_password(password)
        return super().update(instance, validated_data)

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

class ResetPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(min_length=6)
    confirm_password = serializers.CharField(min_length=6)


class PublicUserProfileSerializer(serializers.ModelSerializer):
    addresses = AddressSerializer(many=True, read_only=True)

    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'last_name', 'email', 'phone', 'bio', 'company',
            'job_title', 'profile_image', 'location', 'facebook', 'instagram',
            'twitter', 'youtube', 'github', 'linkedin', 'addresses'
        ]
