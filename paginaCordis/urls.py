
from django.contrib import admin
from django.urls import path
from Cordis.views import (editar_memorial_view,dashboard_view, logout_view, editar_memorial_view, borrar_memorial_view
                        ,index_view, login_view, memorial_view, registro_view, crear_memorial_view, muro_view, gestionar_miembros_view) #Importamos vistas

# Importamos esto para ver las imágenes en desarrollo
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index_view, name='index'),
    path('login/', login_view, name='login'),
    path('memorial/<str:id_perfil>/', memorial_view, name='memorial'),
    path('registro/', registro_view, name='registro'),
    path('crear-memorial/', crear_memorial_view, name='crear_memorial'), 
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('memorial/<str:id_perfil>/editar/', editar_memorial_view, name='editar_memorial'),
    path('memorial/<str:id_perfil>/borrar/', borrar_memorial_view, name='borrar_memorial'),
    path('muro/<str:id_perfil>/', muro_view, name='muro'),
    path('memorial/<str:id_perfil>/gestionar/', gestionar_miembros_view, name='gestionar_miembros'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)