
from django.shortcuts import render, get_object_or_404, redirect
from .models import Memorial, Profile, Post
from .forms import CustomUserCreationForm, PostForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from .forms import CustomUserCreationForm, MemorialForm, Memorial
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST


def index_view(request):
    return render(request, 'index.html') #Muestra el index

#def login_view(request):
    #return render(request, 'login.html') #Muestra el login

# En Cordis/views.py
# Reemplaza tu login_view anterior por esta

def login_view(request):
    if request.method == 'POST':
        # 1. Creamos el formulario con los datos enviados
        form = AuthenticationForm(request, data=request.POST)

        # 2. Verificamos si es válido
        if form.is_valid():
            # 3. 'is_valid()' ya comprobó el usuario y contraseña.
            # Obtenemos el usuario que encontró.
            user = form.get_user()

            # 4. Iniciamos sesión
            login(request, user)

            # 5. Redirigimos al dashboard
            return redirect('dashboard')

        # 6. Si NO es válido (ej. contraseña incorrecta),
        # NO creamos un formulario nuevo. Dejamos que el
        # 'form' con los errores pase al 'render' de abajo.

    else:
        # 7. Si es GET (primera visita), creamos un form vacío
        form = AuthenticationForm()

    # 8. Renderizamos la página con el formulario
    # (ya sea el vacío (7) o el que tiene errores (6))
    return render(request, 'login.html', {'form': form})

def memorial_view(request, id_perfil):
    memorial = get_object_or_404(Memorial, pk=id_perfil) #Busca el memorial en la BD usando el ID de la URL

    # 2. Prepara el "contexto" (los datos para el HTML)
    context = {
        'memorial': memorial
    }

    # 3. Envía los datos al memorial.html
    return render(request, 'memorial.html', context)


# En Cordis/views.py

def registro_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # 1. Guardamos el User (username, pass, email)
            user = form.save()
            
            # 2. Guardamos los datos extra en el Profile
            # El signal ya creó el perfil, solo lo actualizamos
            user.profile.rut = form.cleaned_data['rut']
            user.profile.telefono = form.cleaned_data['telefono']
            user.profile.save() # Guardamos el perfil con los datos nuevos

            # 3. Iniciamos sesión y redirigimos
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'registro.html', {'form': form})

@login_required  # <-- Esta línea protege la vista
def crear_memorial_view(request):
    if request.method == 'POST':
        # Si el formulario se envió...
        form = MemorialForm(request.POST, request.FILES) # No olvides request.FILES para la foto
        if form.is_valid():
            # No guardes en la BD todavía
            memorial = form.save(commit=False) 

            # Asigna el propietario ANTES de guardar
            memorial.propietario = request.user 

            # Ahora sí, guarda el memorial completo en la BD
            memorial.save() 
            

            # Redirige al memorial recién creado
            return redirect('dashboard')
    else:
        # Si se visita la página (GET), muestra el formulario vacío
        form = MemorialForm()

    return render(request, 'crear_memorial.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('dashboard') # Redirigimos a la página de inicio

@login_required # <protege la página
def dashboard_view(request):
    # 1. Obtenemos los memoriales que le pertenecen AL USUARIO conectado
    # (En el futuro, aquí diferenciaremos si es Manager o Miembro)
    memoriales = Memorial.objects.filter(
        Q(propietario=request.user) | Q(miembros=request.user)
    ).distinct()
    
    context = {
        'memoriales_list': memoriales,
        # Pasamos el perfil completo para revisar el rol en el HTML
        'perfil': request.user.profile 
    }
    return render(request, 'dashboard.html', context)

# En Cordis/views.py (al final)

@login_required
def editar_memorial_view(request, id_perfil):
    # 1. Buscamos el memorial que se va a editar
    memorial = get_object_or_404(Memorial, pk=id_perfil)

    # 2. Verificamos permisos:
    # Solo el propietario (Manager) puede editar.
    if not request.user.profile.is_manager() or memorial.propietario != request.user:
        # Si no es manager o no es el dueño, lo echamos al dashboard
        return redirect('dashboard')

    if request.method == 'POST':
        # 3. Si se envió el formulario, lo cargamos con los datos nuevos Y el memorial existente
        form = MemorialForm(request.POST, request.FILES, instance=memorial)
        if form.is_valid():
            form.save() # Guardamos los cambios
            messages.success(request, f"¡Memorial actualizado con éxito!")
            return redirect('dashboard')
    else:
        # 4. Si se visita (GET), cargamos el formulario con los datos existentes
        form = MemorialForm(instance=memorial)
        form.fields['id_perfil'].widget.attrs['readonly'] = True
        form.fields['id_perfil'].widget.attrs['style'] = 'background-color: #eee; color: #777;'

    return render(request, 'editar_memorial.html', {'form': form})

# En Cordis/views.py (al final)

# En Cordis/views.py

# En Cordis/views.py

@login_required
@require_POST  # Esta línea es importante
def borrar_memorial_view(request, id_perfil):
    memorial = get_object_or_404(Memorial, pk=id_perfil)

    # Verificamos permisos
    if not request.user.profile.is_manager() or memorial.propietario != request.user:
        # Si hay un error de permisos, devolvemos un JSON de error
        return JsonResponse({'status': 'error', 'message': 'Permiso denegado'}, status=403)

    # Si todo está bien, borramos
    memorial.delete()

    # --- ★★★ ESTA ES LA LÍNEA MÁS IMPORTANTE ★★★ ---
    # Responde con un JSON de éxito. NO uses 'redirect'.
    return JsonResponse({'status': 'success', 'message': 'Memorial borrado'})

# En Cordis/views.py


# En Cordis/views.py (al final)

@login_required
def muro_view(request, id_perfil):
    # 1. Buscamos el memorial
    memorial = get_object_or_404(Memorial, pk=id_perfil)

    # (Aquí en el futuro añadiremos la lógica de Miembros)

    # 2. Manejar la creación de un nuevo post
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.memorial = memorial      # Asigna el memorial actual
            post.propietario = request.user # Asigna el usuario logueado
            post.save()
            return redirect('muro', id_perfil=memorial.id_perfil) # Redirige al mismo muro
    else:
        # 3. Si es GET, solo muestra un formulario vacío
        form = PostForm()

    # 4. Buscamos todos los posts de ESTE memorial
    #    (usamos 'posts' por el related_name que definimos)
    posts = memorial.posts.all()

    context = {
        'memorial': memorial,
        'posts': posts,
        'form': form
    }
    return render(request, 'muro.html', context)

# En Cordis/views.py

@login_required
def gestionar_miembros_view(request, id_perfil):
    memorial = get_object_or_404(Memorial, pk=id_perfil)

    # 1. Verificamos permisos (SOLO el Manager/Propietario puede estar aquí)
    if not request.user.profile.is_manager() or memorial.propietario != request.user:
        messages.error(request, "No tienes permiso para gestionar este memorial.")
        return redirect('dashboard')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            # 2. LÓGICA PARA AÑADIR POR EMAIL
            email_a_buscar = request.POST.get('email_a_anadir')

            try:
                user_to_add = User.objects.get(email=email_a_buscar)

                if user_to_add == request.user:
                    messages.error(request, "No puedes añadirte a ti mismo como miembro.")
                elif user_to_add in memorial.miembros.all():
                    messages.warning(request, f"'{user_to_add.username}' ya es miembro.")
                else:
                    memorial.miembros.add(user_to_add)
                    messages.success(request, f"¡'{user_to_add.username}' fue añadido como miembro!")

            except User.DoesNotExist:
                messages.error(request, f"No se encontró ningún usuario con el email '{email_a_buscar}'.")

        elif action == 'remove':
            # 3. LÓGICA PARA QUITAR
            user_id = request.POST.get('user_id')
            user_to_remove = get_object_or_404(User, id=user_id)
            memorial.miembros.remove(user_to_remove)
            messages.success(request, f"'{user_to_remove.username}' fue quitado de los miembros.")

        return redirect('gestionar_miembros', id_perfil=id_perfil)

    # 4. LÓGICA GET (mostrar la página)
    miembros_actuales = memorial.miembros.all()

    context = {
        'memorial': memorial,
        'miembros_actuales': miembros_actuales
    }
    return render(request, 'gestionar_miembros.html', context)