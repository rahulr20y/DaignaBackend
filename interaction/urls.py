
from django.urls import path
from interaction.views import CommentApi, CommentReactionApi, ReplyApi, ContentReactionApi

urlpatterns=[
    path('comment',CommentApi.as_view()),
    path('comment/<str:pk>',CommentApi.as_view()),
    path('reply',ReplyApi.as_view()),
    path('reply/<str:pk>',ReplyApi.as_view()),
    path('reaction/post',ContentReactionApi.as_view()),
    path('reaction/post/<str:pk>',ContentReactionApi.as_view()),
    path('reaction/comment',CommentReactionApi.as_view()),
    path('reaction/comment/<str:pk>',CommentReactionApi.as_view()),
]