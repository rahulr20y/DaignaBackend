from django.db import models
from django.contrib.auth.models import User

from familytree.enum import RelationType,GenderType


class Family(models.Model):
    familyid = models.AutoField(primary_key=True)
    unique_name = models.CharField(max_length=50, unique=True, default='')
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=4098, blank=True)
    image = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "family" 


class TreeNode(models.Model):
    treenodeid = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name="treenode_user")
    family = models.ForeignKey(Family, on_delete=models.CASCADE,null=True, related_name="treenode_family")
    gender = models.IntegerField(choices=[(tag, tag.value) for tag in GenderType])
    firstname = models.CharField(max_length=255, blank=True)
    lastname = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "treenode"   


class FamilyRelation(models.Model):
    relationid = models.AutoField(primary_key=True)
    from_treenode = models.ForeignKey(TreeNode, on_delete=models.CASCADE, related_name="from_treenode")
    to_treenode = models.ForeignKey(TreeNode, on_delete=models.CASCADE, related_name="to_treenode")
    relation_type = models.IntegerField(choices=[(tag, tag.value) for tag in RelationType]) 
    family = models.ForeignKey(Family, on_delete=models.CASCADE)

    class Meta:
        db_table = "family_relation"                 