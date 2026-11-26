
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class AccesoVascular(models.Model):

    TIPO_CHOICES = [
        ('FAV', 'Fístula arteriovenosa'),
        ('CVC', 'Catéter venoso central'),
        ('MIX', 'Fístula arteriovenosa + catéter (dos accesos vasculares)'),
    ]

    UBICACION_CHOICES = [
        ('1', 'Brazo derecho'),
        ('2', 'Brazo izquierdo'),
        ('3', 'Miembro inferior derecho'),
        ('4', 'Miembro inferior izquierdo'),
        ('5', 'Yugular derecho'),
        ('6', 'Yugular izquierdo'),
        ('7', 'Femoral derecho'),
        ('8', 'Femoral izquierdo'),
        ('9', 'Dos accesos vasculares: FAV + CVC'),
    ]

    UBICACIONES_POR_TIPO = {
        'FAV': {'1', '2', '3', '4'},
        'CVC': {'5', '6', '7', '8'},
        'MIX': {'9'},
    }

    tipo = models.CharField(
        max_length=3,
        choices=TIPO_CHOICES
    )

    ubicacion = models.CharField(
        max_length=1,
        choices=UBICACION_CHOICES,
        blank=True,
        default=''
    )

    codigo_qr = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        blank=True
    )

    creado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='accesos_creados'
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    activo = models.BooleanField(
        default=True
    )

    def save(self, *args, **kwargs):

        # Permitir registros antiguos sin ubicación,
        # pero exigirla al registrar nuevos accesos.
        if not self.ubicacion:
            if not self.pk or not self.codigo_qr:
                raise ValidationError({
                    'ubicacion': (
                        'Debe seleccionar una ubicación '
                        'para registrar el acceso vascular.'
                    )
                })

        elif self.ubicacion not in self.UBICACIONES_POR_TIPO.get(
            self.tipo, set()
        ):
            raise ValidationError({
                'ubicacion': (
                    'La ubicación seleccionada no corresponde '
                    'al tipo de acceso vascular.'
                )
            })

        # Guardar primero para obtener el ID numérico.
        if not self.pk:
            super().save(*args, **kwargs)

        # Generar el identificador una sola vez.
        if not self.codigo_qr:
            self.codigo_qr = (
                f'{self.tipo}{self.ubicacion}-{self.pk:06d}'
            )
            super().save(update_fields=['codigo_qr'])

    def __str__(self):
        return self.codigo_qr


class Alerta(models.Model):

    NIVEL_CHOICES = [
        ('VERDE', 'Verde'),
        ('AMARILLA', 'Amarilla'),
        ('ROJA', 'Roja'),
    ]

    acceso_vascular = models.ForeignKey(
        AccesoVascular,
        on_delete=models.CASCADE,
        related_name='alertas'
    )

    nivel = models.CharField(
        max_length=10,
        choices=NIVEL_CHOICES
    )

    fecha_hora_atencion = models.DateTimeField()

    # Comentario opcional escrito por el enfermero general.
    comentario = models.TextField(
        blank=True,
        default=''
    )

    fecha_recepcion = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f'{self.acceso_vascular.codigo_qr} - {self.nivel}'
        )
