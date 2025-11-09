
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Memorial
from django import forms
from .models import Memorial, Profile, Post

# En Cordis/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
# No necesitamos Profile aquí, se maneja en la vista

class CustomUserCreationForm(UserCreationForm):
    # Estos son los campos que UserCreationForm NO tiene
    email = forms.EmailField(required=True)
    rut = forms.CharField(max_length=12, label="RUT")
    telefono = forms.CharField(max_length=15, label="Teléfono", required=False)

    class Meta(UserCreationForm.Meta): # <-- HEREDAMOS de la Meta padre
        model = User
        # Añadimos 'email' a la lista de campos del modelo User
        # (El padre solo tiene 'username')
        fields = UserCreationForm.Meta.fields + ('email',)

    # (El método save lo moveremos a la vista,
    # que es donde lo teníamos antes. 
    # Mantenlo simple por ahora.)
    

class MemorialForm(forms.ModelForm):
    class Meta:
        model = Memorial
        # Lista los campos que el usuario DEBE rellenar
        fields = [
            'id_perfil', 
            'nombre', 
            'fecha_nacimiento', 
            'fecha_fallecimiento', 
            'lugar', 
            'epitafio', 
            'foto'
        ]
        # Ocultamos el campo 'propietario' del formulario
        # porque lo asignaremos automáticamente desde la vista.
        exclude = ['propietario']
        widgets = {
            'fecha_nacimiento': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d' # Asegura el formato correcto
            ),
            'fecha_fallecimiento': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
        }

# En Cordis/forms.py (al final)

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # Los campos que el usuario rellenará
        fields = ['texto', 'foto_post']

        # Para que se vea más bonito
        widgets = {
            'texto': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Escribe un recuerdo, anécdota o pensamiento...'}),
        }
        labels = {
            'texto': 'Tu publicación',
            'foto_post': 'Añadir foto (opcional)'
        }