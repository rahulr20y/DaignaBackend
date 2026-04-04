from operator import index
from django import views
from django.urls import path
from feed import views
from django.views.decorators.csrf import csrf_exempt

from django.conf.urls.static import static
from django.conf import settings

urlpatterns=[
    path('departments',views.departmentApi),
    path('departments/<str:id>',views.departmentApi),
    path('feeds/',views.feedApi),
    path('feeds/<str:id>',views.feedApi),
    #path(r'^employee/savefile',views.SaveFile)
]
#+static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)