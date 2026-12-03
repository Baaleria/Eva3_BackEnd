from rest_framework import serializers

from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        fields = '__all__'
        read_only_fields = ['slug']
        # La unicidad se comprueba después de limpiar el código.
        extra_kwargs = {'codigo': {'validators': []}}

    def validate_codigo(self, valor):
        valor = ''.join(valor.split()).upper()
        if not valor:
            raise serializers.ValidationError('El código no puede estar vacío.')

        productos = Producto.objects.filter(codigo=valor)
        if self.instance is not None:
            productos = productos.exclude(pk=self.instance.pk)
        if productos.exists():
            raise serializers.ValidationError('Ya existe otro producto con este código.')
        return valor

    def validate_precio(self, valor):
        if valor <= 0:
            raise serializers.ValidationError('El precio debe ser mayor que 0.')
        return valor
