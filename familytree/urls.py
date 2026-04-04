from django.urls import path
from familytree.views import FamilyApi, TreeNodeApi, FamilyRelationApi,FamilyTreeApi, CheckUniqueFamilyNameAvailability

urlpatterns=[
    path('family',FamilyApi.as_view()),
    path('family/<str:pk>',FamilyApi.as_view()),
    path('checkname/family',CheckUniqueFamilyNameAvailability.as_view()),
    path('treenode',TreeNodeApi.as_view()),
    path('treenode/<str:pk>',TreeNodeApi.as_view()),
    path('relation',FamilyRelationApi.as_view()),
    path('relation/<str:pk>',FamilyRelationApi.as_view()),
    path('familytree/',FamilyTreeApi.as_view()),
]

