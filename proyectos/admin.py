from django.contrib import admin
from .models import Perfil, Proyecto, Tarea, Comentario, HistorialCambios

admin.site.register(Perfil)
admin.site.register(Proyecto)
admin.site.register(Tarea)
admin.site.register(Comentario)
admin.site.register(HistorialCambios)