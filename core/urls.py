
from django.urls import path

from . import views
from . import admin_views
from . import api_views


urlpatterns = [

    # ENFERMERO ESPECIALISTA

    path(
        "especialista/login/",
        views.login_especialista,
        name="login_especialista",
    ),

    path(
        "especialista/",
        views.panel_especialista,
        name="panel_especialista",
    ),

    path(
        "especialista/logout/",
        views.logout_especialista,
        name="logout_especialista",
    ),

    path(
        "especialista/accesos/nuevo/",
        views.registrar_acceso,
        name="registrar_acceso",
    ),

    path(
        "especialista/accesos/<int:pk>/creado/",
        views.acceso_creado,
        name="acceso_creado",
    ),

    path(
        "especialista/accesos/<int:pk>/qr/",
        views.generar_qr,
        name="generar_qr",
    ),

    path(
        "especialista/alertas/",
        views.consultar_alertas,
        name="consultar_alertas",
    ),

    # API DE LA APLICACIÓN MÓVIL

    path(
        "api/alertas/",
        api_views.RegistrarAlertaMovil.as_view(),
        name="api_registrar_alerta",
    ),

    # ADMINISTRADOR

    path(
        "administrador/login/",
        admin_views.login_administrador,
        name="login_administrador",
    ),

    path(
        "administrador/",
        admin_views.panel_administrador,
        name="panel_administrador",
    ),

    path(
        "administrador/especialistas/nuevo/",
        admin_views.crear_especialista,
        name="crear_especialista",
    ),

    path(
        "administrador/logout/",
        admin_views.logout_administrador,
        name="logout_administrador",
    ),
]
