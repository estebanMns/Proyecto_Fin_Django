from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Perfil, Proyecto, Tarea, Comentario, HistorialCambios

Usuario = get_user_model()


# ------------------------
# Serializer: Usuario (simple)
# ------------------------
class UsuarioSerializer(serializers.ModelSerializer):
    """
    Serializer básico para mostrar usuarios.
    No expone contraseñas.
    """
    class Meta:
        model = Usuario
        fields = ["id", "username", "first_name", "last_name", "email"]
        read_only_fields = ["id"]


# ------------------------
# Serializer: Perfil
# ------------------------
class PerfilSerializer(serializers.ModelSerializer):
    """
    Serializer para el modelo Perfil (relacionado 1:1 con Usuario).
    Muestra el usuario anidado de forma simple.
    """
    usuario = UsuarioSerializer(read_only=True)
    usuario_id = serializers.PrimaryKeyRelatedField(
        source="usuario", queryset=Usuario.objects.all(), write_only=True, required=False
    )

    class Meta:
        model = Perfil
        fields = ["id", "usuario", "usuario_id", "rol"]


# ------------------------
# Serializer: Proyecto
# ------------------------
class ProyectoSerializer(serializers.ModelSerializer):
    """
    Serializer para Proyecto.
    - propietario: mostrado como texto (username).
    - propietario_id: para asignar al crear/actualizar.
    - miembros: lista de ids para asignar miembros al proyecto.
    """
    propietario = serializers.StringRelatedField(read_only=True)
    propietario_id = serializers.PrimaryKeyRelatedField(
        source="propietario", queryset=Usuario.objects.all(), write_only=True, required=False
    )
    miembros = serializers.PrimaryKeyRelatedField(many=True, queryset=Usuario.objects.all(), required=False)

    class Meta:
        model = Proyecto
        fields = [
            "id",
            "nombre",
            "descripcion",
            "fecha_inicio",
            "fecha_fin",
            "propietario",
            "propietario_id",
            "miembros",
            "creado_en",
        ]
        read_only_fields = ["id", "creado_en"]

    def create(self, validated_data):
        # Manejo de miembros y propietario si vienen en payload
        miembros_data = validated_data.pop("miembros", [])
        propietario = validated_data.pop("propietario", None)
        # Si no se envía propietario, usar request.user (si está en contexto)
        if propietario is None and self.context.get("request"):
            propietario = self.context["request"].user
        proyecto = Proyecto.objects.create(propietario=propietario, **validated_data)
        if miembros_data:
            proyecto.miembros.set(miembros_data)
        return proyecto

    def update(self, instance, validated_data):
        miembros_data = validated_data.pop("miembros", None)
        propietario = validated_data.pop("propietario", None)
        # Actualizar campos simples
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if propietario is not None:
            instance.propietario = propietario
        instance.save()
        if miembros_data is not None:
            instance.miembros.set(miembros_data)
        return instance


# ------------------------
# Serializer: Tarea
# ------------------------
class TareaSerializer(serializers.ModelSerializer):
    """
    Serializer para Tarea.
    - asignado_a: mostrado como texto.
    - asignado_a_id: para asignar por id.
    - proyecto: se maneja como id (required).
    """
    asignado_a = serializers.StringRelatedField(read_only=True)
    asignado_a_id = serializers.PrimaryKeyRelatedField(
        source="asignado_a", queryset=Usuario.objects.all(), write_only=True, required=False, allow_null=True
    )
    proyecto = serializers.PrimaryKeyRelatedField(queryset=Proyecto.objects.all())

    class Meta:
        model = Tarea
        fields = [
            "id",
            "proyecto",
            "titulo",
            "descripcion",
            "asignado_a",
            "asignado_a_id",
            "fecha_limite",
            "estado",
            "porcentaje_avance",
            "creado_en",
            "actualizado_en",
        ]
        read_only_fields = ["id", "creado_en", "actualizado_en"]

    def validate_porcentaje_avance(self, value):
        """
        Validación: porcentaje entre 0 y 100.
        """
        if value < 0 or value > 100:
            raise serializers.ValidationError("El porcentaje de avance debe estar entre 0 y 100.")
        return value

    def create(self, validated_data):
        # crear tarea normalmente
        tarea = super().create(validated_data)
        return tarea

    def update(self, instance, validated_data):
        # Si cambia porcentaje o estado, se puede registrar en historial desde la vista
        return super().update(instance, validated_data)


# ------------------------
# Serializer: Comentario
# ------------------------
class ComentarioSerializer(serializers.ModelSerializer):
    """
    Serializer para Comentario.
    El autor se asigna automáticamente desde request.user si está disponible en el contexto.
    """
    autor = serializers.StringRelatedField(read_only=True)
    autor_id = serializers.PrimaryKeyRelatedField(
        source="autor", queryset=Usuario.objects.all(), write_only=True, required=False
    )

    class Meta:
        model = Comentario
        fields = ["id", "tarea", "autor", "autor_id", "contenido", "creado_en"]
        read_only_fields = ["id", "autor", "creado_en"]

    def create(self, validated_data):
        # Si el contexto tiene request, asignar autor automáticamente
        request = self.context.get("request", None)
        if request and hasattr(request, "user") and request.user.is_authenticated:
            validated_data["autor"] = request.user
        return super().create(validated_data)


# ------------------------
# Serializer: HistorialCambios
# ------------------------
class HistorialCambiosSerializer(serializers.ModelSerializer):
    usuario = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = HistorialCambios
        fields = ["id", "tarea", "usuario", "cambio", "fecha"]
        read_only_fields = ["id", "usuario", "fecha"]
