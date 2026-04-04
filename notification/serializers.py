
from rest_framework import serializers
from notification.models import Notification
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email']
        
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields=('notificationid','timestamp','content','url','last_updated')