
import re

from rest_framework import serializers

from .models import Alerta


class AlertaMovilSerializer(serializers.Serializer):

    codigo_qr = serializers.CharField(
        max_length=20,
        trim_whitespace=True
    )

    nivel = serializers.ChoiceField(
        choices=Alerta.NIVEL_CHOICES
    )

    fecha_hora_atencion = serializers.DateTimeField()

    comentario = serializers.CharField(
        max_length=5000,
        required=False,
        allow_blank=True,
        default='',
        trim_whitespace=True
    )

    def validate_codigo_qr(self, value):
        codigo = value.strip().upper()

        patron = (
            r'(?:FAV[1-4]|CVC[5-8]|MIX9|FAV|CVC)-\d{6,}'
        )

        if not re.fullmatch(patron, codigo):
            raise serializers.ValidationError(
                'El código QR no tiene un formato válido. '
                'Ejemplos: FAV1-000013, CVC5-000006, '
                'MIX9-000009 o FAV-000005.'
            )

        return codigo

    def validate_fecha_hora_atencion(self, value):
        fecha_original = self.initial_data.get(
            'fecha_hora_atencion', ''
        )

        if not isinstance(fecha_original, str):
            raise serializers.ValidationError(
                'La fecha y hora deben enviarse como texto ISO 8601.'
            )

        fecha_original = fecha_original.strip()

        if not re.search(
            r'(?:Z|[+-]\d{2}:\d{2})$',
            fecha_original
        ):
            raise serializers.ValidationError(
                'La fecha debe incluir la zona horaria, '
                'por ejemplo -05:00.'
            )

        return value

    def validate(self, attrs):
        campos_permitidos = {
            'codigo_qr',
            'nivel',
            'fecha_hora_atencion',
            'comentario',
        }

        if isinstance(self.initial_data, dict):
            campos_extra = (
                set(self.initial_data.keys())
                - campos_permitidos
            )

            if campos_extra:
                raise serializers.ValidationError({
                    'detail': (
                        'Solo se permiten los campos '
                        'codigo_qr, nivel, fecha_hora_atencion '
                        'y comentario.'
                    )
                })

        return attrs
