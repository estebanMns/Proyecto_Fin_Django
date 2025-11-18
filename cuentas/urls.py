from django.urls import path, include
from rest_framework import routers
from . import views

router = routers.DefaultRouter()
# Si vas a tener ViewSets de usuarios, registra aquí, por ejemplo:
# router.register(r'usuarios', views.UsuarioViewSet, basename='usuario')

urlpatterns = [
    path("api/", include(router.urls)),
]
