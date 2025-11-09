
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Memorial, Profile
from simple_history.admin import SimpleHistoryAdmin
from .models import Memorial, Profile, Post


class MemorialAdmin(SimpleHistoryAdmin):
    list_display = ('id_perfil', 'nombre', 'propietario', 'fecha_fallecimiento')
    search_fields = ('nombre', 'id_perfil')
    history_list_display = ('status',) # Muestra si fue Creado, Editado o Borrado

admin.site.register(Memorial, MemorialAdmin) 

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Perfil'
    # --- ASEGÚRATE DE AÑADIR 'rol' AQUÍ ---
    fields = ('rut', 'telefono', 'rol') 

class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)

# Re-registrar el User admin
admin.site.unregister(User) # Quita el registro anterior
admin.site.register(User, UserAdmin) # Vuelve a registrarlo con el perfil

admin.site.register(Post)