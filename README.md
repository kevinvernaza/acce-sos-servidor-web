# Acce-S.O.S – Servidor Web

**Plataforma web para la administración de accesos vasculares, generación de códigos QR y recepción de alertas clínicas provenientes de la aplicación móvil Acce-S.O.S.**

## Descripción

El servidor web de Acce-S.O.S constituye el componente backend del sistema de identificación y seguimiento de accesos vasculares para hemodiálisis. Está desarrollado con Django y permite gestionar los registros de accesos vasculares, administrar usuarios, generar códigos QR y recibir las alertas registradas desde la aplicación móvil.

La plataforma contempla tres tipos de acceso vascular: fístula arteriovenosa (FAV), injerto arteriovenoso (AVG) y catéter venoso central (CVC), incluyendo pacientes con dos accesos vasculares (FAV + CVC).

## Funcionalidades principales

### 1. Panel del enfermero especialista

- Inicio de sesión mediante credenciales.
- Registro de nuevos accesos vasculares.
- Selección del tipo y ubicación del acceso.
- Generación automática de códigos QR únicos.
- Consulta de alertas asociadas a los accesos registrados.
- Visualización del historial de atención.
- Consulta de niveles de alerta, fechas y comentarios recibidos desde la aplicación móvil.

### 2. Panel del administrador

- Inicio de sesión con privilegios de administrador.
- Administración de cuentas de enfermeros especialistas.
- Creación de nuevos usuarios especialistas.
- Consulta y gestión de las cuentas registradas.

### 3. API de comunicación móvil

El servidor dispone de un endpoint REST para recibir las alertas generadas desde Acce-S.O.S.

**Endpoint:**

```http
POST /api/alertas/
```

La API recibe exclusivamente los siguientes campos:

| Campo | Descripción |
|---|---|
| `codigo_qr` | Identificador del acceso vascular. |
| `nivel` | Clasificación de la alerta: VERDE, AMARILLA o ROJA. |
| `fecha_hora_atencion` | Fecha y hora de la valoración en formato ISO 8601 con zona horaria. |
| `comentario` | Comentario opcional del enfermero. |

La API valida los datos recibidos, verifica que el código QR corresponda a un acceso activo y almacena la alerta en la base de datos.

Las respuestas individuales y los resúmenes de los checklists no se reciben ni se almacenan en el servidor.

Para pacientes con dos accesos vasculares (MIX9), la aplicación móvil incorpora una identificación del checklist FAV/AVG o CVC dentro del comentario, permitiendo distinguir ambas valoraciones sin modificar el contrato de la API.

### 4. Gestión de códigos QR

El sistema genera identificadores únicos para cada acceso vascular:

- FAV: fístula arteriovenosa.
- CVC: catéter venoso central.
- MIX: paciente con dos accesos vasculares (FAV + CVC).

El código QR generado contiene únicamente el identificador del acceso vascular.

## Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python | Lenguaje de programación del servidor. |
| Django | Framework de desarrollo backend. |
| Django REST Framework | Construcción de la API REST. |
| SQLite | Base de datos del prototipo. |
| WhiteNoise | Gestión de archivos estáticos. |
| QR Code | Generación de códigos QR. |
| HTML, CSS | Interfaz de la plataforma web. |

## Estructura del proyecto

```text
ServidorWeb/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── core/
│   ├── migrations/
│   ├── templates/
│   │   └── core/
│   ├── models.py
│   ├── forms.py
│   ├── admin_forms.py
│   ├── views.py
│   ├── admin_views.py
│   ├── api_views.py
│   ├── api_serializers.py
│   ├── urls.py
│   └── admin.py
│
├── manage.py
├── requirements.txt
└── db.sqlite3
```

**Descripción de los módulos:**

- `config/`: configuración general del proyecto y rutas principales.
- `core/models.py`: modelos de accesos vasculares y alertas.
- `core/forms.py`: formularios para registrar accesos vasculares.
- `core/admin_forms.py`: formulario de creación de especialistas.
- `core/views.py`: funcionalidades del enfermero especialista.
- `core/admin_views.py`: funcionalidades del administrador.
- `core/api_views.py`: recepción y almacenamiento de alertas móviles.
- `core/api_serializers.py`: validación de los datos enviados por la aplicación móvil.
- `core/templates/`: plantillas HTML de la plataforma web.
- `db.sqlite3`: base de datos local del prototipo, generada al ejecutar las migraciones.

## Instalación y ejecución

### Requisitos

- Python.
- Django.
- Django REST Framework.
- WhiteNoise.
- Biblioteca QR Code con soporte de imágenes.

### 1. Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
```

Ingresar a la carpeta del servidor:

```bash
cd ServidorWeb
```

### 2. Crear un entorno virtual

```bash
python -m venv venv
```

Activar el entorno virtual en Windows:

```powershell
venv\Scripts\activate
```

### 3. Instalar dependencias

Si el proyecto incluye `requirements.txt`:

```bash
pip install -r requirements.txt
```

Si necesitas instalar las dependencias principales manualmente:

```bash
pip install Django djangorestframework whitenoise "qrcode[pil]"
```

### 4. Aplicar migraciones

```bash
python manage.py migrate
```

### 5. Crear un administrador

```bash
python manage.py createsuperuser
```

Seguir las instrucciones para configurar usuario y contraseña.

### 6. Ejecutar el servidor

```bash
python manage.py runserver
```

El servidor estará disponible localmente en:

```text
http://127.0.0.1:8000/
```

## Rutas principales

| Funcionalidad | Ruta |
|---|---|
| Inicio de sesión especialista | `/especialista/login/` |
| Panel especialista | `/especialista/` |
| Registrar acceso vascular | `/especialista/accesos/nuevo/` |
| Consultar alertas | `/especialista/alertas/` |
| Inicio de sesión administrador | `/administrador/login/` |
| Panel administrador | `/administrador/` |
| Crear especialista | `/administrador/especialistas/nuevo/` |
| API de recepción de alertas | `/api/alertas/` |

## Comunicación con la aplicación móvil

Durante las pruebas de laboratorio, la comunicación entre Flutter y Django puede realizarse mediante **ngrok**, permitiendo que los dispositivos móviles accedan al servidor local a través de Internet.

Para habilitar el túnel:

```bash
ngrok http 8000
```

La dirección HTTPS generada debe configurarse en la aplicación móvil y agregarse a los parámetros `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` de Django cuando corresponda.

Si la dirección gratuita de ngrok cambia, debe actualizarse la configuración de conexión de la aplicación móvil.

## Alcance del proyecto

Acce-S.O.S es un prototipo funcional desarrollado para pruebas de laboratorio. Su finalidad es integrar una plataforma web y una aplicación móvil para apoyar la identificación, valoración y seguimiento de accesos vasculares utilizados en hemodiálisis.

El sistema constituye una herramienta de apoyo al personal de enfermería y no reemplaza la valoración ni el juicio clínico profesional.

**Nota de seguridad:** la configuración actual de la API permite solicitudes sin autenticación y está destinada al entorno de pruebas del prototipo. No debe utilizarse con información clínica real sin implementar previamente los controles de seguridad, autenticación y protección de datos correspondientes.

## Autoría

**Proyecto Acce-S.O.S**

Sistema integrado de identificación, valoración y seguimiento de accesos vasculares para hemodiálisis.

---

**Acce-S.O.S | Servidor Web – Django / Python**
