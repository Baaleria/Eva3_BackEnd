from django import forms
from django.utils.text import slugify
from .models import Categoria, Producto


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            'codigo', 'nombre', 'categoria', 'marca', 'contenido', 'descripcion',
            'precio', 'stock', 'estado', 'imagen', 'destacado', 'activo',
        ]
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. SKN-003'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Crema Hidratante Facial'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'marca': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. CeraVe'}),
            'contenido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. 50 ml'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'destacado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data.get('codigo', '').strip().upper()
        existe = Producto.objects.filter(codigo=codigo).exclude(pk=self.instance.pk).exists()
        if existe:
            raise forms.ValidationError("Ya existe un producto con este código.")
        return codigo

    def clean_precio(self):
        precio = self.cleaned_data.get('precio')
        if precio is not None and precio <= 0:
            raise forms.ValidationError("El precio debe ser superior a 0 CLP.")
        return precio


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_nombre(self):
        nombre = ' '.join(self.cleaned_data['nombre'].split())
        categorias = Categoria.objects.exclude(pk=self.instance.pk)
        if categorias.filter(nombre__iexact=nombre).exists():
            raise forms.ValidationError('Ya existe una categoría con este nombre.')
        slug = slugify(nombre)
        if not slug:
            raise forms.ValidationError('El nombre debe contener letras o números para generar el slug.')
        if categorias.filter(slug=slug).exists():
            raise forms.ValidationError('Este nombre genera un slug que ya usa otra categoría.')
        return nombre
