from django.urls import path
from content.views import FeedbackApi, PostApi, PrideApi,FeedApi

urlpatterns=[
    path('feed',FeedApi.as_view()),
    path('post',PostApi.as_view()),
    path('post/<str:pk>',PostApi.as_view()),
    path('feedback',FeedbackApi.as_view()),
    path('feedback/<str:pk>',FeedbackApi.as_view()),
    path('pride',PrideApi.as_view()),
    path('pride/<str:pk>',PrideApi.as_view()),

]