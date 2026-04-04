
from django.urls import path
from notification.views import NotificationApi

urlpatterns=[
    path('notification',NotificationApi.as_view()),
    path('notification/<str:pk>',NotificationApi.as_view()),
]