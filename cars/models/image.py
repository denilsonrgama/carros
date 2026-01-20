#models/image.py
from django.db import models
from .car import Car


class CarImage(models.Model):
    car = models.ForeignKey(Car, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='cars/gallery')

    def __str__(self):
        return f"Imagem de {self.car}"