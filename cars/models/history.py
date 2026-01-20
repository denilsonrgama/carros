#models/histoy.py
from django.db import models
from django.contrib.auth.models import User
from .car import Car


class CarHistory(models.Model):
    ACTIONS = (
        ("create", "Criado"),
        ("update", "Atualizado"),
        ("delete", "Excluído"),
    )

    car = models.ForeignKey(Car, null=True, on_delete=models.SET_NULL)
    car_id_snapshot = models.IntegerField(null=True, blank=True)
    car_model_snapshot = models.CharField(max_length=200, null=True, blank=True)
    car_brand_snapshot = models.CharField(max_length=200, null=True, blank=True)
    action = models.CharField(max_length=10, choices=ACTIONS)
    user = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    timestamp = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.car_model_snapshot} - {self.get_action_display()}"