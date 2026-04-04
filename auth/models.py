from django.db import models
from django.contrib.auth.models import User
from auth.enum import GenderType

class UserProfile(models.Model):
   user = models.ForeignKey(User, on_delete=models.CASCADE, primary_key=True, related_name="userprofile")
   phone = models.CharField(max_length=256, blank=True, null=True)
   image = models.CharField(max_length=256, blank=True, null=True)
   gender = models.IntegerField(choices=[(tag, tag.value) for tag in GenderType], blank=True, null=True) 

   class Meta:
       db_table = "user_profile"


class UserToken(models.Model):
   user = models.ForeignKey(User, on_delete=models.CASCADE, primary_key=True, related_name="usertoken")
   access_token = models.CharField(max_length= 2056, blank=False, null=False)
   refresh_token = models.CharField(max_length= 2056, blank=False, null=False)
   expires_at = models.CharField(max_length= 2056, blank=False, null=False)

   class Meta:
       db_table = "user_token"
