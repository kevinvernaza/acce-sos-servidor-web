
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.parsers import JSONParser

from .models import AccesoVascular, Alerta
from .api_serializers import AlertaMovilSerializer


class RegistrarAlertaMovil(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    def post(self, request):

        # 1. Validar los datos recibidos.
        serializer = AlertaMovilSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data

        # 2. Buscar el acceso vascular existente.
        acceso = AccesoVascular.objects.filter(
            codigo_qr=datos['codigo_qr'],
            activo=True
        ).first()

        if acceso is None:
            return Response(
                {
                    'detail': (
                        'El código QR no existe '
                        'o el acceso vascular está inactivo.'
                    )
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # 3. Evitar duplicados habituales durante la sincronización.
        alerta_existente = Alerta.objects.filter(
            acceso_vascular=acceso,
            nivel=datos['nivel'],
            fecha_hora_atencion=datos['fecha_hora_atencion']
        ).first()

        if alerta_existente:
            return Response(
                self.datos_respuesta(
                    alerta_existente,
                    duplicada=True
                ),
                status=status.HTTP_200_OK
            )

        # 4. Guardar la alerta y su comentario opcional.
        alerta = Alerta.objects.create(
            acceso_vascular=acceso,
            nivel=datos['nivel'],
            fecha_hora_atencion=datos['fecha_hora_atencion'],
            comentario=datos.get('comentario', '')
        )

        # 5. Confirmar la recepción.
        return Response(
            self.datos_respuesta(
                alerta,
                duplicada=False
            ),
            status=status.HTTP_201_CREATED
        )

    @staticmethod
    def datos_respuesta(alerta, duplicada):
        return {
            'id': alerta.pk,
            'codigo_qr': alerta.acceso_vascular.codigo_qr,
            'nivel': alerta.nivel,
            'fecha_hora_atencion': (
                alerta.fecha_hora_atencion.isoformat()
            ),
            'comentario': alerta.comentario,
            'fecha_recepcion': (
                alerta.fecha_recepcion.isoformat()
            ),
            'duplicada': duplicada,
        }
