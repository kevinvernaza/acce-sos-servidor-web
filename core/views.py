
from io import BytesIO

import qrcode

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import AccesoVascular, Alerta
from .forms import AccesoVascularForm


# =========================================================
# VERIFICACIÓN DE ROL
# =========================================================

def es_especialista(user):
    return (
        user.is_authenticated
        and user.groups.filter(name='Especialistas').exists()
    )


# =========================================================
# LOGIN DEL ENFERMERO ESPECIALISTA
# =========================================================

def login_especialista(request):

    if request.user.is_authenticated and es_especialista(request.user):
        return redirect('panel_especialista')

    mensaje_error = None

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is None:
            mensaje_error = 'Usuario o contraseña incorrectos.'

        elif not es_especialista(usuario):
            mensaje_error = (
                'Esta cuenta no tiene permisos de especialista.'
            )

        else:
            login(request, usuario)
            return redirect('panel_especialista')

    return render(
        request,
        'core/login_especialista.html',
        {
            'mensaje_error': mensaje_error
        }
    )


# =========================================================
# PANEL PRINCIPAL DEL ESPECIALISTA
# =========================================================

@login_required(login_url='login_especialista')
def panel_especialista(request):

    if not es_especialista(request.user):
        return redirect('login_especialista')

    return render(
        request,
        'core/panel_especialista.html'
    )


# =========================================================
# CIERRE DE SESIÓN
# =========================================================

@login_required(login_url='login_especialista')
def logout_especialista(request):

    if not es_especialista(request.user):
        return redirect('login_especialista')

    logout(request)

    return redirect('login_especialista')


# =========================================================
# REGISTRAR ACCESO VASCULAR
# =========================================================

@login_required(login_url='login_especialista')
def registrar_acceso(request):

    if not es_especialista(request.user):
        return redirect('login_especialista')

    if request.method == 'POST':

        formulario = AccesoVascularForm(request.POST)

        if formulario.is_valid():

            acceso = formulario.save(commit=False)

            # El sistema asigna automáticamente al especialista
            # que inició sesión. No se elige manualmente.
            acceso.creado_por = request.user

            acceso.save()

            return redirect(
                'acceso_creado',
                pk=acceso.pk
            )

    else:
        formulario = AccesoVascularForm()

    return render(
        request,
        'core/registrar_acceso.html',
        {
            'formulario': formulario
        }
    )


# =========================================================
# MOSTRAR ACCESO REGISTRADO
# =========================================================

@login_required(login_url='login_especialista')
def acceso_creado(request, pk):

    if not es_especialista(request.user):
        return redirect('login_especialista')

    acceso = get_object_or_404(
        AccesoVascular,
        pk=pk,
        creado_por=request.user
    )

    return render(
        request,
        'core/acceso_creado.html',
        {
            'acceso': acceso
        }
    )


# =========================================================
# GENERAR IMAGEN QR
# =========================================================

@login_required(login_url='login_especialista')
def generar_qr(request, pk):

    if not es_especialista(request.user):
        return redirect('login_especialista')

    acceso = get_object_or_404(
        AccesoVascular,
        pk=pk,
        creado_por=request.user
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )

    # El QR contiene únicamente el identificador.
    qr.add_data(acceso.codigo_qr)
    qr.make(fit=True)

    imagen = qr.make_image(
        fill_color='black',
        back_color='white'
    )

    buffer = BytesIO()

    imagen.save(
        buffer,
        format='PNG'
    )

    return HttpResponse(
        buffer.getvalue(),
        content_type='image/png'
    )


# =========================================================
# CONSULTAR ALERTAS HISTÓRICAS
# =========================================================

@login_required(login_url='login_especialista')
def consultar_alertas(request):

    if not es_especialista(request.user):
        return redirect('login_especialista')

    codigo_qr = request.GET.get(
        'codigo_qr', ''
    ).strip().upper()

    acceso = None
    alertas = []
    mensaje_error = None

    if codigo_qr:

        # El especialista solo puede consultar los accesos
        # que están asociados a su propia cuenta.
        acceso = AccesoVascular.objects.filter(
            codigo_qr__iexact=codigo_qr,
            creado_por=request.user
        ).first()

        if acceso is None:

            mensaje_error = (
                'No se encontró un acceso vascular con ese '
                'identificador en sus registros.'
            )

        else:

            # Mostrar primero las atenciones más recientes.
            alertas = acceso.alertas.order_by(
                '-fecha_hora_atencion'
            )

    return render(
        request,
        'core/consultar_alertas.html',
        {
            'codigo_qr': codigo_qr,
            'acceso': acceso,
            'alertas': alertas,
            'mensaje_error': mensaje_error,
        }
    )
