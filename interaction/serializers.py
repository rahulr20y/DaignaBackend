
from rest_framework import serializers
from interaction.models import Reaction, Comment
from django.contrib.auth.models import User
from auth.serializers import UserProfileSerializer

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        
class ReactionSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    class Meta:
        model = Reaction
        fields=('reactionid','parentid','parent_type','user','status','reaction_type','last_updated','created_at')


class CommentSerializer(serializers.ModelSerializer):
    postedby = UserProfileSerializer()
    class Meta:
        model = Comment
        fields=('commentid','parentid','comment_parent','postedby','status','body','last_updated','created_at','reply_count','reaction_count')

