
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm


User = get_user_model()


class EspecialistaCreationForm(UserCreationForm):

    first_name = forms.CharField(
        label="Nombres",
        max_length=150,
        required=True,
    )

    last_name = forms.CharField(
        label="Apellidos",
        max_length=150,
        required=True,
    )

    email = forms.EmailField(
        label="Correo electrónico",
        required=False,
    )

    class Meta:
        model = User

        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
        )

        labels = {
            "username": "Nombre de usuario",
            "first_name": "Nombres",
            "last_name": "Apellidos",
            "email": "Correo electrónico",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["username"].label = "Nombre de usuario"
        self.fields["username"].help_text = (
            "Este será el usuario que utilizará para iniciar sesión."
        )

        self.fields["password1"].label = "Contraseña inicial"
        self.fields["password1"].help_text = (
            "Establezca una contraseña segura para la cuenta."
        )

        self.fields["password2"].label = "Confirmar contraseña"
        self.fields["password2"].help_text = (
            "Escriba nuevamente la misma contraseña."
        )

        placeholders = {
            "username": "Ejemplo: enfermero01",
            "first_name": "Nombres del especialista",
            "last_name": "Apellidos del especialista",
            "email": "correo@ejemplo.com",
            "password1": "Defina una contraseña",
            "password2": "Confirme la contraseña",
        }

        for name, field in self.fields.items():
            field.widget.attrs.update({
                "class": "form-control",
                "placeholder": placeholders.get(name, ""),
            })

        self.fields["password1"].widget.attrs.update({
            "autocomplete": "new-password",
        })

        self.fields["password2"].widget.attrs.update({
            "autocomplete": "new-password",
        })
