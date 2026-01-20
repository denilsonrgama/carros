#admin.py
from django.contrib import admin
from .models import Brand, Car, CarHistory, CarImage, CarInventory
from django.utils.html import format_html

# Inline das imagens
class CarImageInline(admin.TabularInline):
    model = CarImage
    extra = 3

# Admin do carro
@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    inlines = [CarImageInline]

    list_display = (
        'idCar',
        'photo_preview',
        'model',
        'brand',
        'factory_year',
        'model_year',
        'value',
        'user',
    )
    list_filter = (
        'brand',
        'model_year',
        'factory_year',
    )
    search_fields = (
        'model',
        'brand__name',
        'plate',
    )
    ordering = ('-idCar',)
    list_editable = ('value',)
    readonly_fields = ('idCar',)

    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" style="height: 50px; border-radius: 6px;" />',
                obj.photo.url
            )
        return "Sem imagem"
    photo_preview.short_description = "Foto"

# Admin de marca
@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('idBrand', 'name')
    search_fields = ('name',)

# Admin de imagens
@admin.register(CarImage)
class CarImageAdmin(admin.ModelAdmin):
    list_display = ('car', 'image')

# Admin de inventário
@admin.register(CarInventory)
class CarInventoryAdmin(admin.ModelAdmin):
    list_display = ('cars_count', 'cars_value', 'created_at')  # corrigido aqui

# Admin do histórico
@admin.register(CarHistory)
class CarHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'car_id_snapshot', 
        'car_model_snapshot', 
        'car_brand_snapshot', 
        'action', 
        'user', 
        'timestamp'
    )
    list_filter = ('action', 'timestamp', 'user')
    search_fields = ('car_model_snapshot', 'car_brand_snapshot', 'car_id_snapshot')
    ordering = ('-timestamp',)
