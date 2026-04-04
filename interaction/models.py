from email.policy import default
from enum import Enum
from random import choices
from django.db import models
from django.contrib.auth.models import User
from datetime import datetime
from django.utils import timezone
from auth.models import UserProfile
from interaction.enum import ReactionType, ParentType


# Create your models here.


class Reaction(models.Model):
    reactionid = models.AutoField(primary_key=True)
    parentid = models.IntegerField(default=0)
    parent_type = models.IntegerField(choices=[(tag, tag.value) for tag in ParentType], default=ParentType.Content)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.IntegerField(default=1)
    reaction_type = models.IntegerField(choices=[(tag, tag.value) for tag in ReactionType],default=ReactionType.Like)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reaction" 


class Comment(models.Model):
    commentid = models.AutoField(primary_key=True)
    parentid = models.IntegerField(default=0)
    comment_parent = models.ForeignKey('self', on_delete=models.CASCADE, default=None, blank=True, null=True)
    postedby = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    status = models.IntegerField(default=1)
    body = models.CharField(max_length=4098, blank=False)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now=True)
    reply_count = models.IntegerField(default=0)
    reaction_count = models.IntegerField(default=0)

    class Meta:
        db_table = "comment"        
