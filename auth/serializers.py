from rest_framework import serializers
from auth.models import UserProfile
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_superuser', 'date_joined']

class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    # image_url = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ['user', 'phone', 'image', 'gender']

    # def get_image_url(self, obj):
    #     return (None if obj.new_name==None  else "https://bhisarasocial1.s3.us-east-2.amazonaws.com/"+obj.new_name)
