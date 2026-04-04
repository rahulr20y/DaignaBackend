from rest_framework import serializers
from familytree.models import Family, FamilyRelation, TreeNode
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username']
        
class FamilySerializer(serializers.ModelSerializer):
    class Meta:
        model=Family
        fields=('familyid','unique_name','name','description','image') 

class TreeNodeSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    family = FamilySerializer()
    class Meta:
        model=TreeNode
        fields=('treenodeid','user','family','gender','firstname','lastname') 

class FamilyRelationSerializer(serializers.ModelSerializer):
    from_treenode=TreeNodeSerializer()
    to_treenode = TreeNodeSerializer()
    class Meta:
        model=FamilyRelation
        fields=('relationid','from_treenode','to_treenode','relation_type','family') 