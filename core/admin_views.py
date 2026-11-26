
from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    get_user_model,
    login,
    logout,
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from .admin_forms import EspecialistaCreationForm


User = get_user_model()


# =====================================================
# VALIDAR ROL ADMINISTRADOR
# =====================================================

def es_administrador(user):
    return (
        user.is_authenticated
        and user.is_superuser
    )


# =====================================================
# LOGIN DEL ADMINISTRADOR
# =====================================================

def login_administrador(request):

    if es_administrador(request.user):
        return redirect("panel_administrador")

    mensaje_error = None

    if request.method == "POST":

        username = request.POST.get(
            "username", ""
        ).strip()

        password = request.POST.get(
            "password", ""
        )

        usuario = authenticate(
            request,
            username=username,
            password=password,
        )

        if usuario is not None and usuario.is_superuser:

            login(request, usuario)

            return redirect("panel_administrador")

        mensaje_error = (
            "Credenciales incorrectas o cuenta sin permisos "
            "de administrador."
        )

    return render(
        request,
        "core/login_administrador.html",
        {
            "mensaje_error": mensaje_error,
        },
    )


# =====================================================
# PANEL PRINCIPAL DEL ADMINISTRADOR
# =====================================================

@login_required(login_url="login_administrador")
def panel_administrador(request):

    if not es_administrador(request.user):
        return redirect("login_administrador")

    # Garantizar que exista el grupo que utiliza
    # el login actual del enfermero especialista.
    Group.objects.get_or_create(
        name="Especialistas"
    )

    especialistas = (
        User.objects
        .filter(groups__name="Especialistas")
        .order_by("username")
        .distinct()
    )

    return render(
        request,
        "core/panel_administrador.html",
        {
            "especialistas": especialistas,
        },
    )


# =====================================================
# CREAR UNA CUENTA DE ESPECIALISTA
# =====================================================

@login_required(login_url="login_administrador")
def crear_especialista(request):

    if not es_administrador(request.user):
        return redirect("login_administrador")

    if request.method == "POST":

        formulario = EspecialistaCreationForm(
            request.POST
        )

        if formulario.is_valid():

            especialista = formulario.save(
                commit=False
            )

            # La cuenta creada nunca será administrador.
            especialista.is_active = True
            especialista.is_staff = False
            especialista.is_superuser = False

            especialista.save()

            # Vincular al grupo que reconoce el login.
            grupo, creado = Group.objects.get_or_create(
                name="Especialistas"
            )

            especialista.groups.add(grupo)

            messages.success(
                request,
                (
                    f'La cuenta "{especialista.username}" '
                    "se creó correctamente y ya puede utilizar "
                    "el login del especialista."
                ),
            )

            return redirect("panel_administrador")

    else:

        formulario = EspecialistaCreationForm()

    return render(
        request,
        "core/crear_especialista.html",
        {
            "formulario": formulario,
        },
    )


# =====================================================
# CERRAR SESIÓN DEL ADMINISTRADOR
# =====================================================

@login_required(login_url="login_administrador")
@require_POST
def logout_administrador(request):

    if not es_administrador(request.user):
        return redirect("login_administrador")

    logout(request)

    return redirect("login_administrador")
