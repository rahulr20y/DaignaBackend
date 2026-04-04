
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import JSONParser

import requests, json, datetime, pytz
from datetime import timedelta

from auth.models import UserToken
from auth.views import constructAuthURL, refreshGoogleToken
from notification.models import Notification
from notification.serializers import NotificationSerializer

class NotificationApi(APIView):
    def get(self, request, format=None):
        notifications = Notification.objects.order_by('-last_updated').all()
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            notification_data = request.data
            meet_link = ""
            status_code = 200
            refresh_response = {}
            relogin = False
            
            if notification_data.get('meet'):
                try:
                    user_token = UserToken.objects.get(user=request.user)
                    refresh_response = refreshGoogleToken(user_token.refresh_token)
                    
                    if 'access_token' not in refresh_response:
                        relogin = True
                    else:
                        reqUrl = "https://www.googleapis.com/calendar/v3/calendars/primary/events?conferenceDataVersion=1"
                        headers = {
                            "Authorization": f"Bearer {refresh_response['access_token']}",
                            "Content-Type": "application/json"
                        }
                        payload = {
                            "conferenceDataVersion": 1,
                            "summary": notification_data.get('title', 'Notification Event'),
                            "description": notification_data.get('content', ''),
                            "start": {"dateTime": notification_data.get('start')},
                            "end": {"dateTime": notification_data.get('end')},
                            "conferenceData": {
                                "createRequest": {
                                    "requestId": f"meet_{datetime.datetime.now().timestamp()}",
                                    "conferenceSolutionKey": {"type": "hangoutsMeet"}
                                }
                            }
                        }
                        
                        api_res = requests.post(reqUrl, json=payload, headers=headers)
                        if api_res.status_code == 200:
                            api_res_json = api_res.json()
                            meet_link = api_res_json.get('hangoutLink', '')
                            user_token.access_token = refresh_response['access_token']
                            user_token.save()
                        else:
                            status_code = api_res.status_code
                            relogin = True
                except UserToken.DoesNotExist:
                    relogin = True

                if relogin:
                    auth_data = constructAuthURL(notification_data.get('redirect_uri'), [
                        "openid", 
                        "https://www.googleapis.com/auth/userinfo.email",
                        "https://www.googleapis.com/auth/userinfo.profile", 
                        "https://www.googleapis.com/auth/calendar", 
                        "https://www.googleapis.com/auth/calendar.events"
                    ])
                    return Response({
                        "message": "Re-authentication required", 
                        "status": 401, 
                        "relogin": True, 
                        "data": auth_data
                    }, status=status.HTTP_401_UNAUTHORIZED)

            notification = Notification(content=notification_data.get('content', ''), url=meet_link)
            notification.save()
            serializer = NotificationSerializer(notification)
            
            return Response({
                "message": "Notification created", 
                "status": status_code, 
                "data": serializer.data
            })
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk, format=None):
        try:
            notification = Notification.objects.get(post=pk)
            notification.content = request.data.get('content', notification.content)
            notification.url = request.data.get('url', notification.url)
            notification.save()
            serializer = NotificationSerializer(notification)
            return Response({"message": "Updated Successfully!", "data": serializer.data})  
        except Notification.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk, format=None):
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)

        try:
            notification = Notification.objects.get(post=pk)
            notification.delete()
            return Response({"message": "Deleted Successfully"}) 
        except Notification.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

