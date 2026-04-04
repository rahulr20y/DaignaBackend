
import requests, json, os, uuid, datetime, pytz
from django.conf import settings
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
from django.core.serializers.json import DjangoJSONEncoder

from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.parsers import JSONParser
from rest_framework_simplejwt.tokens import RefreshToken

from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from dj_rest_auth.registration.views import SocialLoginView
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from requests_oauthlib import OAuth2Session

from auth.enum import GenderType
from auth.models import UserProfile, UserToken
from auth.serializers import UserProfileSerializer, UserSerializer
from content.models import Asset
from content.UploadAsset import UploadAsset

# Load from environment variables for security
Client_ID = os.getenv('GOOGLE_CLIENT_ID')
Client_secret = os.getenv('GOOGLE_CLIENT_SECRET')

os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

class GoogleLogin(SocialLoginView):
    authentication_classes = [] 
    adapter_class = GoogleOAuth2Adapter
    callback_url = "http://localhost:3000/get-response/"
    client_class = OAuth2Client

def constructAuthURL(redirect_uri, scope="https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile openid"):
    oauth = OAuth2Session(Client_ID, redirect_uri=redirect_uri, scope=scope)
    authorization_base_url = "https://accounts.google.com/o/oauth2/v2/auth"
    authorization_url, state = oauth.authorization_url(authorization_base_url, access_type="offline", prompt="consent")
    return {"redirectURI": authorization_url, "state": state}

def refreshGoogleToken(refresh_token):
    params = {
        "grant_type": "refresh_token",
        "client_id": Client_ID,
        "client_secret": Client_secret,
        "refresh_token": refresh_token
    }
    r = requests.post("https://www.googleapis.com/oauth2/v4/token", data=params)
    return r.json()

@api_view(['GET','POST'])
@authentication_classes([])
@permission_classes([])
def getAuthURL(request):
    try:
        req_data = JSONParser().parse(request)
        data = constructAuthURL(req_data['redirect_uri'])
        return Response({"message": "Auth URL created successfully", "status": 200, "data": data})
    except Exception as e:
        return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@authentication_classes([])
@permission_classes([])
def fetchToken(request):  
    try:
        user_cred = JSONParser().parse(request)
        scope = "https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile openid"
        if user_cred.get('enable_meet') == "true":
            scope = ["openid", "https://www.googleapis.com/auth/userinfo.email", "https://www.googleapis.com/auth/userinfo.profile", "https://www.googleapis.com/auth/calendar", "https://www.googleapis.com/auth/calendar.events"]

        oauth = OAuth2Session(Client_ID, redirect_uri=user_cred['redirect_uri'], scope=scope)
        token = oauth.fetch_token('https://accounts.google.com/o/oauth2/token', code=user_cred['code'], client_secret=Client_secret)

        user_info = oauth.get('https://www.googleapis.com/oauth2/v1/userinfo').json()
        email = user_info['email']

        if User.objects.filter(email=email).exists():
            user = User.objects.get(email=email)
            user_token = UserToken.objects.get(user=user)
            user_token.access_token = token['access_token']
            user_token.refresh_token = token.get('refresh_token', user_token.refresh_token)
            user_token.expires_at = token['expires_at']
            user_token.save()
            user_profile = UserProfile.objects.get(user=user)
        else:
            username = user_info['given_name'] + user_info['family_name'] + uuid.uuid4().hex[:5]
            while User.objects.filter(username=username).exists():
                username = user_info['given_name'] + user_info['family_name'] + uuid.uuid4().hex[:5]

            user = User.objects.create_user(username, user_info['email'])
            user.first_name = user_info['given_name']
            user.last_name = user_info['family_name']
            user.save()

            user_profile = UserProfile(user=user)
            user_profile.image = "https://diagnavillagesocial1.s3.us-east-2.amazonaws.com/commonpic.jpg"
            user_profile.save()

            user_token = UserToken(user=user, access_token=token['access_token'], refresh_token=token.get('refresh_token', ''), expires_at=token['expires_at'])
            user_token.save()

        user.last_login = datetime.datetime.now()
        user.save()
        
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh_token': str(refresh),
            'access_token': str(refresh.access_token),
            'profile': UserProfileSerializer(user_profile).data
        })
    except Exception as e:
        return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class UserApi(APIView):
    def get(self, request, pk, format=None):
        try:
            user = User.objects.get(username=pk)
            user_profile = UserProfile.objects.get(user=user)
            return Response(UserProfileSerializer(user_profile).data)
        except User.DoesNotExist:
            return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request, format=None):
        try:
            user = request.user
            user_profile = UserProfile.objects.get(user=user)
            
            if request.FILES:
                for file in request.FILES.getlist('new_image'):
                    old_name, new_name, assetURL, type, extension = UploadAsset(file)
                    user_profile.image = "https://diagnavillagesocial1.s3.us-east-2.amazonaws.com/" + new_name
            
            user.save()
            user_profile.save()
            return Response({"message": "Updated data!", "data": UserProfileSerializer(user_profile).data})  
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, format=None): 
        try:
            user = request.user
            user.delete()
            return Response({"message": "Deleted Successfully"}) 
        except Exception as e:
            return Response({"message": "Failed to Delete"}, status=status.HTTP_400_BAD_REQUEST)  

class UserSearchApi(APIView):
    def get(self, request, format=None):
        searchtext = request.GET.get('searchtext','')
        users = User.objects.filter(
            Q(username__icontains=searchtext) | 
            Q(first_name__icontains=searchtext) | 
            Q(last_name__icontains=searchtext)
        ).values('username', 'first_name', 'last_name')
        return Response({"message": "Success", "data": list(users)})
