
from django import forms

from .models import AccesoVascular


class AccesoVascularForm(forms.ModelForm):

    class Meta:
        model = AccesoVascular

        fields = [
            'tipo',
            'ubicacion',
        ]

        labels = {
            'tipo': 'Tipo de acceso vascular',
            'ubicacion': 'Ubicación exacta del acceso',
        }

        widgets = {
            'tipo': forms.Select(
                attrs={
                    'class': 'campo-formulario',
                }
            ),
            'ubicacion': forms.Select(
                attrs={
                    'class': 'campo-formulario',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # La ubicación es obligatoria para los nuevos registros.
        self.fields['tipo'].required = True
        self.fields['ubicacion'].required = True

    def clean(self):
        cleaned_data = super().clean()

        tipo = cleaned_data.get('tipo')
        ubicacion = cleaned_data.get('ubicacion')

        if tipo and ubicacion:
            ubicaciones_validas = (
                AccesoVascular.UBICACIONES_POR_TIPO.get(
                    tipo, set()
                )
            )

            if ubicacion not in ubicaciones_validas:
                self.add_error(
                    'ubicacion',
                    'La ubicación no corresponde al tipo '
                    'de acceso seleccionado.'
                )

        return cleaned_data
