from django.urls import path
from django.conf import settings
from django.conf.urls.static import static


from . import views
from .views import (
    CarsListView,
    CarDetailView,
    NewCarsView,
    CarUpdateView,
    CarAuditListView,
)

urlpatterns = [
    path('', CarsListView.as_view(), name='cars'),
    path('car/<int:pk>/', CarDetailView.as_view(), name='car_details'),
    path('edit/<int:pk>/', CarUpdateView.as_view(), name='car_update'),
    path('car/<int:pk>/delete/', views.CarDeleteView.as_view(), name='car_delete'),
    path('car/<int:pk>/delete-main-image/', views.delete_car_image, name='car_delete_main_image'),
    path('car-image/<int:pk>/delete/', views.delete_car_image, name='car_delete_gallery_image'),
    path('new_car/', NewCarsView.as_view(), name='new_car'),
    path('auditoria/', CarAuditListView.as_view(), name='car_audit'),
    path("auditoria/export/", views.export_car_audit_excel, name="car_audit_export"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
