"""api URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from . import views
from auth.views import GoogleLogin,getAuthURL, fetchToken

urlpatterns = [
    path('admin/', admin.site.urls),
    path('checkserver/',views.index.as_view(),name='index'),
    # path('accounts/', include('allauth.urls')),
    # path('auth/', include('dj_rest_auth.urls')),
    path('auth/google/', fetchToken, name='google_login'),
    #path('auth/google/', GoogleLogin.as_view(), name='google_login'),
    path('auth/authizationURL',getAuthURL,name='getAuthURL'),
    #path('auth/hw',hello_world,name="hello_world"),
    #path('auth/create_meet',createMeet,name="create_meet"),

    #apps
    path('api/',include('auth.urls')),
    path('api/', include('feed.urls')),
    path('api/', include('content.urls')),
    path('api/', include('interaction.urls')),
    path('api/', include('notification.urls')),
    path('api/', include('familytree.urls')),
]
