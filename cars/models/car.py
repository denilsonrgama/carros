#models/cars.py
from django.db import models
from django.contrib.auth.models import User
from django.templatetags.static import static
from .brand import Brand


class Car(models.Model):
    idCar = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='car_user', verbose_name='Usuário')
    model = models.CharField(max_length=200, verbose_name='Modelo')
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name='car_brand', verbose_name='Marca')
    factory_year = models.IntegerField(blank=True, null=True, verbose_name='Ano/Fabrica')
    model_year = models.IntegerField(blank=True, null=True, verbose_name='Ano/Modelo')
    plate = models.CharField(max_length=10, blank=True, null=True, verbose_name='Placa')
    value = models.FloatField(blank=True, null=True, verbose_name='Preço')
    photo = models.ImageField(upload_to='cars/', blank=True, null=True, verbose_name='Foto')
    bio = models.TextField(blank=True, null=True, verbose_name='Descrição/Bio')

    def __str__(self):
        return self.model

    @property
    def photo_url(self):
        if self.photo and hasattr(self.photo, 'url'):
            return self.photo.url
        return static('media/cars/default-car.jpg')