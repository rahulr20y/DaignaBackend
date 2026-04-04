from datetime import datetime
from pyexpat import model
from django.db import models
from django.contrib.auth.models import User

# Create your models here.
#Ctrl+Shift+P or View->Command Palette.
#Convert Indentation to Spaces

class Departments(models.Model):
    DepartmentId = models.AutoField(primary_key=True)
    DepartmentName = models.CharField(max_length=500)

    class Meta:
        db_table = "feed_departments"


class FeedPost(models.Model):
    postId = models.AutoField(primary_key=True)
    description = models.CharField(max_length=255, blank=True)
    asset = models.CharField(max_length=100, blank=True)
    date_posted = models.DateTimeField(default=datetime.now)
    user_name = models.ForeignKey(User, on_delete=models.CASCADE)
    tags = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.description
    class Meta:
        db_table = "feed_post"      

