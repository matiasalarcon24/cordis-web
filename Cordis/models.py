from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import User
from simple_history.models import HistoricalRecords

class Memorial(models.Model):
    # Usamos un ID de texto para que coincida con tu idea original de ?p=IDxxx
    propietario = models.ForeignKey(User, on_delete=models.CASCADE)
    miembros = models.ManyToManyField(User, related_name='memoriales_miembro', blank=True)
    id_perfil = models.CharField(max_length=100, unique=True, primary_key=True)
    nombre = models.CharField(max_length=200)
    fecha_nacimiento = models.DateField()
    fecha_fallecimiento = models.DateField()
    lugar = models.CharField(max_length=200, blank=True, null=True)
    epitafio = models.TextField(blank=True, null=True)
    # Las fotos se guardarán en una carpeta 'fotos/'
    foto = models.ImageField(upload_to='fotos/', blank=True, null=True)
    history = HistoricalRecords()

    def __str__(self):
        return self.nombre
    

class Profile(models.Model):
    class Role(models.TextChoices):
        MIEMBRO = 'MIEMBRO', 'Miembro'
        MANAGER = 'MANAGER', 'Manager'
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    rut = models.CharField(max_length=12, blank=True)
    telefono = models.CharField(max_length=15, blank=True)
    rol = models.CharField(
        max_length=10, 
        choices=Role.choices, 
        default=Role.MIEMBRO
    )

    def __str__(self):
        return f'Perfil de {self.user.username}'
    
    def __str__(self):
        return f'Perfil de {self.user.username}'
    
    def is_manager(self):
        return self.rol == self.Role.MANAGER
    

#-------------------------------------------------------------------------

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


# En Cordis/models.py (al final)

class Post(models.Model):
    # El memorial al que pertenece esta publicación
    memorial = models.ForeignKey(Memorial, on_delete=models.CASCADE, related_name='posts')
    # El usuario que escribió la publicación
    propietario = models.ForeignKey(User, on_delete=models.CASCADE)

    # El contenido
    texto = models.TextField()
    foto_post = models.ImageField(upload_to='posts_fotos/', blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Ordena los posts del más nuevo al más viejo
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f'Post de {self.propietario.username} en {self.memorial.nombre}'