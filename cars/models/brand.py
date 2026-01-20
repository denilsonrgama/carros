#models/brand.py
from django.db import models


class Brand(models.Model):
    idBrand = models.AutoField(primary_key=True) 
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name
