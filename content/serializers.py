from rest_framework import serializers
from content.models import Asset, Content, ContentAssetAssociation, Feedback, Post, Feedback, Pride
from interaction.models import Reaction
from interaction.enum import ParentType
from django.contrib.auth.models import User
from auth.serializers import UserProfileSerializer


class FeedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post, Content, Asset, ContentAssetAssociation
        fields = ['Post.body_obj', 'Post.body', 'Asset.old_name', 'Content.contentid']

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username']


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model=Asset
        fields=('assetid','asset_type','new_name')


class ContentAssetAssociationSerializer(serializers.ModelSerializer):
    asset = AssetSerializer()
    
    class Meta:
        model=ContentAssetAssociation
        fields=('id', 'asset')

        
class ContentSerializer(serializers.ModelSerializer):
    postedby = UserProfileSerializer()
    
    class Meta:
        model=Content
        fields=('contentid','postedby','content_type','visibility','status','last_updated','created_at','comment_count','reaction_count')   


class PostSerializer(serializers.ModelSerializer):
    post = ContentSerializer()
    image = serializers.SerializerMethodField()
    reaction = serializers.SerializerMethodField()

    class Meta:
        model=Post
        fields = '__all__'
        # fields=('post','body','body_obj', 'image')

    def get_image(self, obj):
        image = ContentAssetAssociation.objects.filter(content=obj.post)
        img_objs = ContentAssetAssociationSerializer(image, many=True).data
        return ["https://diagnavillagesocial1.s3.us-east-2.amazonaws.com/"+k['asset']['new_name'] for k in img_objs]

    def get_reaction(self, obj):
        return Reaction.objects.filter(parent_type=ParentType.Content, parentid=obj.post_id, status=1, user=self.context.get("user")).exists()
    # def to_representation(self, instance):
    #    response_dict = dict()
    #    response_dict[instance.section_id] = {
    #        'actions': ActionsSerializer(instance.actions.all(), many=True).data,
    #        'risks': RiskSerializer(instance.risks.all(), many=True).data
    #    }
    #    return response_dict    


class FeedbackSerializer(serializers.ModelSerializer):
    feedback = ContentSerializer()
    class Meta:
        model=Feedback
        fields=('feedback','body','body_obj')


class PrideSerializer(serializers.ModelSerializer):
    pride = ContentSerializer()
    class Meta:
        model=Pride
        fields=('pride','body','body_obj')


