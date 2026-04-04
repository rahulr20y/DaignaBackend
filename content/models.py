from django.db import models
from django.contrib.auth.models import User
from django.forms import IntegerField
from auth.models import UserProfile
from content.enum import ContentType
from django.utils import timezone

class Content(models.Model):
    contentid = models.AutoField(primary_key=True)
    postedby = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    content_type = models.IntegerField(choices=[(tag, tag.value) for tag in ContentType])  # Choices is a list of Tuple
    visibility = models.IntegerField(default=1)
    status = models.IntegerField(default=1)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now=True)
    comment_count = models.IntegerField(default=0)
    reaction_count = models.IntegerField(default=0)

    class Meta:
        db_table = "content" 


class Post(models.Model):
    post = models.ForeignKey(Content, on_delete=models.CASCADE, primary_key=True, related_name="content_post")
    body = models.CharField(max_length=4098, blank=True)
    body_obj = models.JSONField(null=True)

    class Meta:
        db_table = "post" 


class Feedback(models.Model):
    feedback = models.ForeignKey(Content, on_delete=models.CASCADE, primary_key=True, related_name="content_feedback")
    body = models.CharField(max_length=4098, blank=True)
    body_obj = models.JSONField(null=True)
    class Meta:
        db_table = "feedback" 


class Pride(models.Model):
    pride = models.ForeignKey(Content, on_delete=models.CASCADE, primary_key=True, related_name="content_pride")
    body = models.CharField(max_length=4098, blank=True)
    body_obj = models.JSONField(null=True)

    class Meta:
        db_table = "pride"


class Asset(models.Model):
    assetid = models.AutoField(primary_key=True)
    asset_type = models.CharField(max_length=255, blank=True)
    old_name = models.CharField(max_length=255, blank=True)
    new_name = models.CharField(max_length=255, blank=True)
    size = models.FloatField(default=0.0)

    class Meta:
        db_table = "asset"  



class ContentAssetAssociation(models.Model):
    id = models.AutoField(primary_key=True)
    content = models.ForeignKey(Content, on_delete=models.CASCADE)
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE)

    class Meta:
        db_table = 'content_asset_association'









