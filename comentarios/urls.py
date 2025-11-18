from django.urls import path, include
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
# router.register(r'comentarios', views.ComentarioViewSet, basename='comentario')

urlpatterns = [
    path("api/", include(router.urls)),
]
