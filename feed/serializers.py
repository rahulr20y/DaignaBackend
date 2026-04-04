from rest_framework import serializers
from feed.models import Departments, FeedPost

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model=Departments 
        fields=('DepartmentId','DepartmentName')


class FeedPostSerializer(serializers.ModelSerializer):
    class Meta:
        model=FeedPost
        fields=('postId','description','asset','date_posted','user_name','tags')