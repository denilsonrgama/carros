# models/inventory.py
from django.db import models
from .car import Car



class CarInventory(models.Model):
    cars_count = models.IntegerField(default=0)
    cars_value = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  
    created_at = models.DateTimeField(auto_now_add=True)  # <-- corrige aqui

    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.cars_count} - {self.cars_value}'

