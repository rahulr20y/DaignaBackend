from email import message
from rest_framework.decorators import api_view,authentication_classes, permission_classes
from rest_framework import status
from datetime import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import authentication, permissions
from django.contrib.auth.models import User


# @api_view(['GET'])
# @authentication_classes([])
# @permission_classes([])
# def index(request):
#     date = datetime.now().strftime("%d/%m/%y %H:%M:%S")
#     message = "server is up and running on: "
#     return Response(data= message+date, status=status.HTTP_200_OK)


class index(APIView):
    """
    View to list all users in the system.

    * Requires token authentication.
    * Only admin users are able to access this view.
    """
    #authentication_classes = [authentication.TokenAuthentication]
    #permission_classes = [permissions.IsAdminUser]

    authentication_classes = []
    permission_classes = []

    def get(self, request, format=None):
        """
        Return a list of all users.
        """
        # usernames = [user.username for user in User.objects.all()]
        # return Response(usernames)

        date = datetime.now().strftime("%d/%m/%y %H:%M:%S")
        message = "server is up and running on: "
        return Response(data= message+date, status=status.HTTP_200_OK)