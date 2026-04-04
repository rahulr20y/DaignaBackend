
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
from django.core.files.storage import default_storage
from django.views.decorators.csrf import csrf_exempt

from feed.models import Departments, FeedPost
from feed.serializers import DepartmentSerializer, FeedPostSerializer

@api_view(['GET', 'POST', 'PUT', 'DELETE'])
def feedApi(request, id=0):
    if request.method == 'GET':
        posts = FeedPost.objects.all()
        serializer = FeedPostSerializer(posts, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = FeedPostSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Added Successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'PUT':
        try:
            post = FeedPost.objects.get(postId=id)
            serializer = FeedPostSerializer(post, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({"message": "Updated Successfully"})
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except FeedPost.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)
            
    elif request.method == 'DELETE':
        try:
            post = FeedPost.objects.get(postId=id)
            post.delete()
            return Response({"message": "Deleted Successfully"})
        except FeedPost.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET', 'POST', 'PUT', 'DELETE'])
def departmentApi(request, id=0):
    if request.method == 'GET':
        departments = Departments.objects.all()
        serializer = DepartmentSerializer(departments, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = DepartmentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Added Successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'PUT':
        try:
            department = Departments.objects.get(DepartmentId=id)
            serializer = DepartmentSerializer(department, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({"message": "Updated Successfully"})
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Departments.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)
            
    elif request.method == 'DELETE':
        try:
            department = Departments.objects.get(DepartmentId=id)
            department.delete()
            return Response({"message": "Deleted Successfully"})
        except Departments.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

@csrf_exempt
@api_view(['POST'])
def SaveFile(request):
    if 'file' not in request.FILES:
        return Response({"message": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)
    file = request.FILES['file']
    file_name = default_storage.save(file.name, file)
    return Response(file_name)