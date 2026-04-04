from django.db import models

class Notification(models.Model):
    notificationid = models.AutoField(primary_key=True)
    timestamp = models.TimeField(auto_now=True)
    content = models.CharField(max_length=4098)
    url = models.CharField(max_length=256)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "notification" 

