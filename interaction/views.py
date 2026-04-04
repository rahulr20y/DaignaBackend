
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import JSONParser

from interaction.enum import ParentType, ReactionType
from interaction.models import Comment, Reaction
from content.models import Content
from interaction.serializers import CommentSerializer, ReactionSerializer
from auth.models import UserProfile

class ContentReactionApi(APIView):
    def get(self, request, pk, format=None):
        reactions = Reaction.objects.filter(parentid=pk)
        serializer = ReactionSerializer(reactions, many=True)
        return Response(serializer.data)

    def post(self, request, format=None): 
        try:
            parent_id = request.data.get('parentid')
            if not parent_id:
                return Response({"message": "parentid is required"}, status=status.HTTP_400_BAD_REQUEST)

            reaction, created = Reaction.objects.get_or_create(
                user=request.user, 
                parentid=parent_id, 
                parent_type=ParentType.Content,
                defaults={'reaction_type': ReactionType.Like, 'status': 1}
            )

            delta = 0
            is_liked = True
            if not created:
                if reaction.status == 1:
                    reaction.status = 0
                    delta = -1
                    is_liked = False
                else:
                    reaction.status = 1
                    delta = 1
                    is_liked = True
                reaction.save()
            else:
                delta = 1

            content = Content.objects.get(contentid=parent_id)
            content.reaction_count = max(0, content.reaction_count + delta)
            content.save()        
            
            return Response({
                "message": "Success", 
                "reaction": is_liked, 
                "count": content.reaction_count
            })  
        except Content.DoesNotExist:
            return Response({"message": "Content not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None): 
        try:
            reaction = Reaction.objects.get(reactionid=pk)
            reaction.delete()
            return Response({"message": "Deleted Successfully"})  
        except Reaction.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

class CommentReactionApi(APIView):
    def get(self, request, format=None):
        reactions = Reaction.objects.all()
        serializer = ReactionSerializer(reactions, many=True)
        return Response(serializer.data)

    def post(self, request, format=None): 
        try:
            parent_id = request.data.get('parentid')
            reaction, created = Reaction.objects.get_or_create(
                user=request.user, 
                parentid=parent_id, 
                parent_type=ParentType.Comment,
                defaults={'reaction_type': ReactionType.Like, 'status': 1}
            )

            delta = 1 if created else (1 if reaction.status == 0 else -1)
            if not created:
                reaction.status = 1 if reaction.status == 0 else 0
                reaction.save()

            comment = Comment.objects.get(commentid=parent_id)
            comment.reaction_count = max(0, comment.reaction_count + delta)
            comment.save()        
            
            return Response({
                "message": "Success", 
                "data": CommentSerializer(comment).data
            })  
        except Comment.DoesNotExist:
            return Response({"message": "Comment not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class CommentApi(APIView):
    def get(self, request, pk, format=None):
        comments = Comment.objects.filter(parentid=pk).order_by('-last_updated')
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    def post(self, request, format=None): 
        try:
            parent_id = request.data.get('parentid')
            user_profile = UserProfile.objects.get(user=request.user)
            comment = Comment(parentid=parent_id, postedby=user_profile, body=request.data.get('body')) 
            comment.save()
            
            content = Content.objects.get(contentid=parent_id)
            content.comment_count += 1
            content.save()
            
            return Response({
                "message": "Added Successfully!", 
                "data": CommentSerializer(comment).data
            }, status=status.HTTP_201_CREATED) 
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk, format=None):
        try:
            comment = Comment.objects.get(commentid=pk)
            if comment.postedby.user != request.user:
                return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
            
            comment.body = request.data.get('body', comment.body)
            comment.save()
            return Response({"message": "Updated Successfully!", "data": CommentSerializer(comment).data}) 
        except Comment.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk, format=None): 
        try:
            comment = Comment.objects.get(commentid=pk)
            if comment.postedby.user != request.user:
                return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
            
            content = Content.objects.get(contentid=comment.parentid)
            content.comment_count = max(0, content.comment_count - 1)
            content.save()
            comment.delete()
            return Response({"message": "Deleted Successfully"})   
        except Comment.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

class ReplyApi(APIView):
    def get(self, request, pk, format=None):
        replies = Comment.objects.filter(comment_parent=pk)
        serializer = CommentSerializer(replies, many=True)
        return Response(serializer.data)

    def post(self, request, format=None): 
        try:
            parent_id = request.data.get('comment_parent')
            parent_comment = Comment.objects.get(commentid=parent_id)
            user_profile = UserProfile.objects.get(user=request.user)
            
            reply = Comment(comment_parent=parent_comment, postedby=user_profile, body=request.data.get('body')) 
            reply.save()
            
            parent_comment.reply_count += 1
            parent_comment.save()
            
            return Response({
                "message": "Added Successfully!", 
                "data": CommentSerializer(reply).data
            }, status=status.HTTP_201_CREATED) 
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None): 
        try:
            reply = Comment.objects.get(commentid=pk)
            if reply.postedby.user != request.user:
                return Response({"message": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
            
            parent_comment = reply.comment_parent
            parent_comment.reply_count = max(0, parent_comment.reply_count - 1)
            parent_comment.save()
            reply.delete()
            return Response({"message": "Deleted Successfully"})   
        except Comment.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

