from datetime import date
from django import forms
from .models.inventory import Car


# Formulário baseado em ModelForm (usado nas views)
class CarModelForm(forms.ModelForm):
    # Campo para múltiplos arquivos (não ligado diretamente ao modelo)
    images = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Car
        fields = ['model', 'brand', 'factory_year', 'model_year', 'plate', 'value', 'photo', 'bio']
        widgets = {
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for visible in self.visible_fields():
            visible.field.widget.attrs['class'] = 'form-control'

            
            # ou desta forma omitindo campos:
            # fields = ['model','brand', 'factory_year', 'model_year', 'plate', 'value']            
            # o metodo save já esta incluso no ModelForm

    def clean_value(self):
        value = self.cleaned_data.get('value')
        current_year = date.today().year
        if value is not None and value < 20000:
            self.add_error('value', 'O valor do carro não pode ser menor que R$ 20.000,00.')
        return value
  
    def clean_factory_year(self):
        factory_year = self.cleaned_data.get('factory_year')
        current_year = date.today().year
        if factory_year is not None and factory_year < 1970 or factory_year > current_year:
            raise forms.ValidationError(f"Só aceitamos carros cujo ano de fabricação esteja entre 1970 e {current_year}.")
        return factory_year


    def clean_model_year(self):
        model_year = self.cleaned_data.get('model_year')
        current_year = date.today().year
        if model_year is not None and model_year < 1970 or model_year > current_year:
            raise forms.ValidationError(f"Só aceitamos carros cujo ano modelo esteja entre 1970 e {current_year}.")
        return model_year
    


# Formulário comum (não baseado em ModelForm)
# class CarForm(forms.Form):
#     model = forms.CharField(label='Modelo', max_length=100)
#     brand = forms.ModelChoiceField(Brand.objects.all(), label='Marca')
#     factory_year = forms.IntegerField(label='Ano de Fabricação')
#     model_year = forms.IntegerField(label='Ano Modelo')
#     plate = forms.CharField(label='Placa', max_length=10)
#     value = forms.FloatField(label='Preço')
#     photo = forms.ImageField(label='Foto', required=False)

#     def save(self):
#         car = Car(
#             model=self.cleaned_data['model'],
#             brand=self.cleaned_data['brand'],
#             factory_year=self.cleaned_data['factory_year'],
#             model_year=self.cleaned_data['model_year'],
#             plate=self.cleaned_data['plate'],
#             value=self.cleaned_data['value'],
#             photo=self.cleaned_data.get('photo')
#         )
#         car.save()
#         return car


class CarForm(forms.ModelForm):
    remove_image = forms.BooleanField(
        required=False,
        label="Remover foto atual"
    )

    photo = forms.ImageField(
        required=False,
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'})
    )

    # Campo extra para múltiplos uploads (não vinculado ao modelo)
    images = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Car
        fields = "__all__"
        exclude = ['user', 'photo']  # 'user' é setado automaticamente, 'photo' é tratado separadamente

        widgets = {
            "model": forms.TextInput(attrs={"class": "form-control"}),
            "brand": forms.Select(attrs={"class": "form-control"}),
            "factory_year": forms.NumberInput(attrs={"class": "form-control"}),
            "model_year": forms.NumberInput(attrs={"class": "form-control"}),
            "plate": forms.TextInput(attrs={"class": "form-control"}),
            "value": forms.NumberInput(attrs={"class": "form-control"}),
            "photo": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }