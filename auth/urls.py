from django.urls import path
from auth.views import UserApi,UserSearchApi

urlpatterns=[
    path('user',UserApi.as_view()),
    path('user/<str:pk>',UserApi.as_view()),
    path('user/search/',UserSearchApi.as_view())
]