from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from .models.inventory import Car, CarInventory
from django.db.models import Sum
from openai_api.client import get_car_ai_bio


def car_inventory_update():
    cars_count=Car.objects.count()
    cars_value=Car.objects.aggregate(
        total_value=Sum('value')
    )['total_value']
    CarInventory.objects.create(
        cars_count=cars_count,
        cars_value=cars_value if cars_value else 0.0
    )

@receiver(pre_save, sender=Car)
def car_pre_save(sender, instance, **kwargs):
    if not instance.bio:
        ai_bio = get_car_ai_bio(
            brand=instance.brand.name,
            model_name=instance.model,
            model_year=instance.model_year
        )
        instance.bio = ai_bio



@receiver(post_save, sender=Car)
def car_post_save(sender, instance, **kwargs):
    car_inventory_update()


@receiver(post_delete, sender=Car)
def car_post_delete(sender, instance, **kwargs):
    car_inventory_update()