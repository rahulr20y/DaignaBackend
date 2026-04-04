from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
from content.enum import ContentType
from auth.models import UserProfile
from content.models import Content, Feedback, Post, Pride, Asset, ContentAssetAssociation
from content.serializers import ContentSerializer, FeedSerializer, FeedbackSerializer, PostSerializer, PrideSerializer
from content.UploadAsset import UploadAsset

class FeedApi(generics.ListAPIView):
    serializer_class = PostSerializer
    
    def get_queryset(self):
        return Post.objects.order_by('-post__last_updated').all()

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True, context={'user': request.user})
        return Response(serializer.data)

class PostApi(APIView):
    def get(self, request, pk, format=None):
        try:
            post = Post.objects.get(post=pk)
            serializer = PostSerializer(post, context={'user': request.user})
            return Response(serializer.data)
        except Post.DoesNotExist:
            return Response({"message": "Post not found"}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request, format=None):
        post_data = request.data
        try:
            user_profile = UserProfile.objects.get(user=request.user)
            content = Content(postedby=user_profile, content_type=ContentType.Post)
            content.save()
            post = Post(post=content, body=post_data.get('body'), body_obj=post_data.get('body_obj'))
            post.save()
            
            if request.FILES:
                for file in request.FILES.getlist('files'):
                    old_name, new_name, assetURL, type, extension = UploadAsset(file)
                    asset = Asset(asset_type=type, old_name=old_name, new_name=new_name, size=file.size)
                    asset.save()
                    ContentAssetAssociation(asset=asset, content=content).save()
            
            serializer = PostSerializer(post)
            return Response({"message": "Added Successfully!", "data": serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"message": f"Failed to add: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk, format=None):
        try:
            post = Post.objects.get(post=pk)
            if post.post.postedby.user != request.user:
                return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
            
            post.body = request.data.get('body', post.body)
            post.body_obj = request.data.get('body_obj', post.body_obj)
            post.save()
            serializer = PostSerializer(post)
            return Response({"message": "Updated Successfully!", "data": serializer.data})
        except Post.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk, format=None):
        try:
            content = Content.objects.get(contentid=pk)
            if content.postedby.user == request.user:
                content.delete()
                return Response({"message": "Deleted Successfully"})
            return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
        except Content.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

class FeedbackApi(APIView):
    def get(self, request, format=None):
        feedbacks = Feedback.objects.order_by('-feedback__last_updated').all()
        serializer = FeedbackSerializer(feedbacks, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        try:
            user_profile = UserProfile.objects.get(user=request.user)
            content = Content(postedby=user_profile, content_type=ContentType.Feedback)
            content.save()
            feedback = Feedback(feedback=content, body=request.data.get('body'), body_obj=request.data.get('body_obj'))
            feedback.save()
            serializer = FeedbackSerializer(feedback)
            return Response({"message": "Added Successfully!", "data": serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"message": f"Failed to add: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk, format=None):
        try:
            feedback = Feedback.objects.get(feedback=pk)
            if feedback.feedback.postedby.user != request.user:
                return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
            feedback.body = request.data.get('body', feedback.body)
            feedback.save()
            serializer = FeedbackSerializer(feedback)
            return Response({"message": "Updated Successfully!", "data": serializer.data})
        except Feedback.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk, format=None):
        try:
            content = Content.objects.get(contentid=pk)
            if content.postedby.user == request.user:
                content.delete()
                return Response({"message": "Deleted Successfully"})
            return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
        except Content.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

class PrideApi(APIView):
    def get(self, request, format=None):
        prides = Pride.objects.order_by('-pride__last_updated').all()
        serializer = PrideSerializer(prides, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        try:
            user_profile = UserProfile.objects.get(user=request.user)
            content = Content(postedby=user_profile, content_type=ContentType.Pride)
            content.save()
            pride = Pride(pride=content, body=request.data.get('body'), body_obj=request.data.get('body_obj'))
            pride.save()
            serializer = PrideSerializer(pride)
            return Response({"message": "Added Successfully!", "data": serializer.data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"message": f"Failed to add: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None):
        try:
            content = Content.objects.get(contentid=pk)
            if content.postedby.user == request.user:
                content.delete()
                return Response({"message": "Deleted Successfully"})
            return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
        except Content.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)
