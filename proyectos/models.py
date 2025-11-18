from django.db import models
from django.contrib.auth.models import User

# -------------------------------------------
# 1. Modelo Perfil (Para manejar roles)
# -------------------------------------------
class Perfil(models.Model):
    ROLES = (
        ('admin', 'Administrador'),
        ('miembro', 'Miembro'),
    )

    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    rol = models.CharField(max_length=20, choices=ROLES, default='miembro')

    def __str__(self):
        return f"{self.usuario.username} - {self.get_rol_display()}"


# -------------------------------------------
# 2. Modelo Proyecto
# -------------------------------------------
class Proyecto(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, null=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(blank=True, null=True)
    creado_por = models.ForeignKey(User, on_delete=models.CASCADE, related_name="proyectos_creados")

    def __str__(self):
        return self.nombre


# -------------------------------------------
# 3. Modelo Tarea
# -------------------------------------------
class Tarea(models.Model):
    ESTADOS = (
        ('pendiente', 'Pendiente'),
        ('en_progreso', 'En Progreso'),
        ('completada', 'Completada'),
    )

    proyecto = models.ForeignKey(Proyecto, on_delete=models.CASCADE, related_name="tareas")
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, null=True)
    asignado_a = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    fecha_limite = models.DateField()
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    porcentaje_avance = models.IntegerField(default=0)  # Para estadísticas

    def __str__(self):
        return f"{self.titulo} ({self.estado})"


# -------------------------------------------
# 4. Modelo Comentario
# -------------------------------------------
class Comentario(models.Model):
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE, related_name="comentarios")
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    contenido = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comentario de {self.autor.username} en {self.tarea.titulo}"


# -------------------------------------------
# 5. Modelo Historial de Cambios
# -------------------------------------------
class HistorialCambios(models.Model):
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE, related_name="historial")
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    cambio = models.CharField(max_length=255)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Historial - {self.tarea.titulo}"
