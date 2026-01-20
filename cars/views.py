# views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
import json

from .models import Car, CarImage, CarHistory
from .forms import CarForm, CarModelForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required

import openpyxl
from django.http import HttpResponse

# ------------------------------
# Home view
# ------------------------------
class HomeView(View):
    def get(self, request):
        latest_cars = Car.objects.order_by('-idCar')[:3]
        return render(request, 'cars/home.html', {'latest_cars': latest_cars})

# ------------------------------
# Lista geral de carros
# ------------------------------
class CarListView(ListView):
    model = Car
    template_name = 'cars/cars_list.html'
    context_object_name = 'cars'
    ordering = ['-idCar']

# ------------------------------
# Lista de carros do sistema
# ------------------------------
class CarsListView(LoginRequiredMixin, ListView):
    model = Car
    template_name = 'cars/cars.html'
    context_object_name = 'cars'
    ordering = ['-idCar']
    login_url = 'login'

    def get_queryset(self):
        queryset = Car.objects.order_by('-idCar')
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(model__icontains=search) |
                Q(brand__name__icontains=search) |
                Q(factory_year__icontains=search) |
                Q(model_year__icontains=search) |
                Q(plate__icontains=search)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['ultimo'] = self.request.session.get('ultimo_carro_adicionado')
        context['recem_adicionado'] = self.request.session.pop('recem_adicionado', False)
        return context

# ------------------------------
# Criar novo carro
# ------------------------------
class NewCarsView(LoginRequiredMixin, CreateView):
    model = Car
    form_class = CarModelForm
    template_name = 'cars/new_car.html'
    success_url = reverse_lazy('cars')
    login_url = 'login'

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)

        # Criar histórico
        CarHistory.objects.create(
            car=self.object,
            action="create",
            user=self.request.user,
            description="Carro criado"
        )

        # Atualizar sessão
        self.request.session['ultimo_carro_adicionado'] = form.instance.model
        self.request.session['recem_adicionado'] = True
        return response

# ------------------------------
# Detalhes do carro
# ------------------------------
class CarDetailView(DetailView):
    model = Car
    template_name = 'cars/details.html'
    context_object_name = 'car'
    pk_url_kwarg = 'pk'

# ------------------------------
# Editar carro
# ------------------------------
class CarUpdateView(LoginRequiredMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = 'cars/edit.html'
    success_url = reverse_lazy('cars')
    login_url = 'login'

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not (self.object.user == request.user or request.user.is_staff):
            messages.error(request, "Você não tem permissão para editar este carro.")
            return redirect("cars")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['car'] = self.object
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.form_class(request.POST, request.FILES, instance=self.object)

        if form.is_valid():
            changes = list(form.changed_data)
            if 'photo' in request.FILES:
                changes.append('foto_principal')
            if request.FILES.getlist('gallery'):
                changes.append('galeria')

            car = form.save()

            if changes:
                CarHistory.objects.create(
                    car=car,
                    action="update",
                    user=request.user,
                    description="Campos alterados: " + ", ".join(changes)
                )

            # Atualiza foto principal
            if 'photo' in request.FILES:
                if car.photo:
                    car.photo.delete(save=False)
                car.photo = request.FILES['photo']
                car.save()
                

            # Adiciona imagens à galeria
            for img in request.FILES.getlist('gallery'):
                CarImage.objects.create(car=car, image=img)

            messages.success(request, "Carro atualizado com sucesso!")
            return self.render_to_response(self.get_context_data(form=form))

        return self.render_to_response(self.get_context_data(form=form))

# ------------------------------
# Excluir imagem via AJAX
# ------------------------------
@login_required
def delete_car_image(request, pk):
    if request.method != "POST":
        return JsonResponse({"success": False}, status=405)

    data = json.loads(request.body)
    delete_type = data.get("type")

    if delete_type == "main":
        car = get_object_or_404(Car, pk=pk)
        if not (car.user == request.user or request.user.is_staff):
            return JsonResponse({"success": False, "message": "Sem permissão"}, status=403)
        if car.photo:
            car.photo.delete(save=False)
            car.photo = None
            car.save()

        # Registrar histórico antes do delete
        CarHistory.objects.create(
            car=car,
            car_id_snapshot=car.idCar,
            car_model_snapshot=car.model,
            car_brand_snapshot=car.brand.name,
            action="delete",
            user=request.user,
            description="Foto principal removida"
        )
        return JsonResponse({"success": True})

    elif delete_type == "gallery":
        img = get_object_or_404(CarImage, pk=pk)  
        if not (img.car.user == request.user or request.user.is_staff):
            return JsonResponse({"success": False, "message": "Sem permissão"}, status=403)
        img.image.delete(save=False)
        img.delete()
        return JsonResponse({"success": True})         

    return JsonResponse({"success": False, "message": "Tipo inválido"})

    
# ------------------------------
# Excluir carro completo
# ------------------------------
class CarDeleteView(LoginRequiredMixin, View):
    login_url = "login"

    def post(self, request, pk):
        car = get_object_or_404(Car, pk=pk)

        if not request.user.is_staff:
            messages.error(request, "Você não tem permissão para excluir este carro.")
            return redirect("cars")

        # Registrar histórico antes do delete
        CarHistory.objects.create(
            car=car,
            car_id_snapshot=car.idCar,
            car_model_snapshot=car.model,
            car_brand_snapshot=car.brand.name,
            action="delete",
            user=request.user,
            description="Carro excluído permanentemente"
        )

        # Apagar imagens da galeria
        for img in car.images.all():
            img.image.delete(save=False)
            img.delete()

        # Apagar foto principal
        if car.photo:
            car.photo.delete(save=False)

        # Excluir carro
        car.delete()

        messages.success(request, "Carro excluído com sucesso!")
        return redirect("cars")

# ------------------------------
# Auditoria de carros
# ------------------------------
class CarAuditListView(LoginRequiredMixin, ListView):
    model = CarHistory
    template_name = "cars/car_audit.html"
    context_object_name = "logs"
    ordering = ["-timestamp"]

    def get_queryset(self):
        qs = CarHistory.objects.all().order_by("-timestamp")
        if not self.request.user.is_staff:
            qs = qs.filter(user=self.request.user)

        action = self.request.GET.get("action")
        user_id = self.request.GET.get("user")
        start = self.request.GET.get("start")
        end = self.request.GET.get("end")

        if action:
            qs = qs.filter(action=action)
        if user_id:
            qs = qs.filter(user_id=user_id)
        if start:
            qs = qs.filter(timestamp__date__gte=start)
        if end:
            qs = qs.filter(timestamp__date__lte=end)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["actions"] = CarHistory.ACTIONS
        context["users"] = User.objects.filter(carhistory__isnull=False).distinct()
        return context



@login_required
def export_car_audit_excel(request):
    # Apenas admins podem exportar todos; usuários normais exportam só os seus logs
    qs = CarHistory.objects.all().order_by("-timestamp")
    if not request.user.is_staff:
        qs = qs.filter(user=request.user)

    # Aplicar filtros GET (mesmos do template)
    action = request.GET.get("action")
    user_id = request.GET.get("user")
    start = request.GET.get("start")
    end = request.GET.get("end")

    if action:
        qs = qs.filter(action=action)
    if user_id:
        qs = qs.filter(user_id=user_id)
    if start:
        qs = qs.filter(timestamp__date__gte=start)
    if end:
        qs = qs.filter(timestamp__date__lte=end)

    # Criar planilha
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Auditoria de Carros"

    # Cabeçalho
    ws.append(["Data", "Carro", "Ação", "Usuário", "Descrição"])

    # Linhas
    for log in qs:
        usuario = log.user.username if log.user else "Sistema"
        carro = log.car_model_snapshot if log.car_model_snapshot else str(log.car)
        acao = {
            "create": "Criado",
            "update": "Atualizado",
            "delete": "Excluído",
            "restore": "Restaurado"
        }.get(log.action, log.action)
        ws.append([log.timestamp.strftime("%d/%m/%Y %H:%M"), carro, acao, usuario, log.description])

    # Resposta HTTP com Excel
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="auditoria_carros.xlsx"'
    wb.save(response)
    return response
