from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes


from .forms import CategoriaForm, ProductoForm
from .models import Categoria, Producto
from .serializers import ProductoSerializer


def lista(request):
    query = request.GET.get('q', '').strip()
    categoria_slug = request.GET.get('categoria', '')
    orden = request.GET.get('orden', 'recientes')

    productos = Producto.objects.filter(activo=True).select_related('categoria')

    if categoria_slug:
        productos = productos.filter(categoria__slug=categoria_slug)

    if query:
        productos = productos.filter(
            Q(nombre__icontains=query) |
            Q(codigo__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(marca__icontains=query) |
            Q(categoria__nombre__icontains=query)
        )

    ordenes_validos = {
        'precio_asc': 'precio',
        'precio_desc': '-precio',
        'nombre_asc': 'nombre',
        'recientes': '-fecha_creacion',
    }
    productos = productos.order_by(ordenes_validos.get(orden, '-fecha_creacion'))

    paginador = Paginator(productos, 6)
    pagina = paginador.get_page(request.GET.get('page'))
    categorias = Categoria.objects.filter(activo=True)

    return render(request, 'catalogo/lista.html', {
        'productos': pagina,
        'categorias': categorias,
        'categoria_seleccionada': categoria_slug,
        'query_actual': query,
        'orden_actual': orden,
        'total_resultados': productos.count(),
    })


def detalle(request, slug):
    producto = get_object_or_404(
        Producto.objects.select_related('categoria'), slug=slug, activo=True
    )
    return render(request, 'catalogo/detalle.html', {'producto': producto})


def es_administrador(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def gestion(request):
    productos = Producto.objects.select_related('categoria').order_by('categoria__nombre', 'nombre')
    return render(request, 'catalogo/gestion.html', {'productos': productos})


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def crear(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f'Producto "{producto.nombre}" creado correctamente.')
            return redirect('catalogo:gestion')
    else:
        form = ProductoForm()
    return render(request, 'catalogo/producto.html', {
        'form': form,
        'titulo': 'Nuevo producto',
    })


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def editar(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == 'POST':
        form = ProductoForm(
            request.POST,
            request.FILES,
            instance=producto,
        )
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f"Producto '{producto.nombre}' actualizado.",
            )
            return redirect('catalogo:gestion')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'catalogo/producto.html', {
        'form': form,
        'producto': producto,
        'titulo': 'Editar Producto',
        'boton_texto': 'Actualizar',
    })


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def eliminar(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == 'POST':
        nombre = producto.nombre
        producto.delete()
        messages.success(request, f'Producto "{nombre}" eliminado.')
        return redirect('catalogo:gestion')

    return render(
        request,
        'catalogo/conf_eliminar.html',
        {'producto': producto},
    )


@api_view(['GET', 'POST'])
#@permission_classes([IsAuthenticated])
def lista_productos(request):
    if request.method == 'GET':
        productos = Producto.objects.all()
        serializer = ProductoSerializer(productos, many=True)
        return Response(serializer.data)

    serializer = ProductoSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
#@permission_classes([IsAuthenticated])
def detalle_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'GET':
        serializer = ProductoSerializer(producto)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = ProductoSerializer(producto, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    producto.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
def auditoria_stock(request):
    productos = Producto.objects.filter(activo=True).order_by('stock')
    serializer = ProductoSerializer(productos, many=True)
    return Response(serializer.data)


def consumo_api(request):
    return render(request, 'catalogo/api_productos.html')


def vista_auditoria_stock(request):
    return render(request, 'catalogo/auditoria_stock.html', {})


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def gestion_categorias(request):
    categorias = Categoria.objects.annotate(total_productos=Count('productos'))
    return render(request, 'catalogo/gestion_categorias.html', {'categorias': categorias})


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def crear_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save()
            messages.success(request, f'Categoría "{categoria.nombre}" creada correctamente.')
            return redirect('catalogo:gestion_categorias')
    else:
        form = CategoriaForm()
    return render(request, 'catalogo/categoria_form.html', {
        'form': form,
        'titulo': 'Nueva categoría',
    })


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def editar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, f'Categoría "{categoria.nombre}" actualizada correctamente.')
            return redirect('catalogo:gestion_categorias')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'catalogo/categoria_form.html', {
        'form': form,
        'titulo': 'Editar categoría',
    })


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
@require_POST
def desactivar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    categoria.activo = False
    categoria.save(update_fields=['activo'])
    messages.success(request, f'Categoría "{categoria.nombre}" desactivada. Puedes reactivarla desde editar.')
    return redirect('catalogo:gestion_categorias')


@login_required
@user_passes_test(es_administrador, login_url='catalogo:lista')
def eliminar_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    if request.method == 'POST':
        nombre = categoria.nombre
        try:
            categoria.delete()
            messages.success(request, f'Categoría "{nombre}" eliminada correctamente.')
        except ProtectedError:
            messages.error(request, 'No se puede eliminar la categoría porque tiene productos asociados. Puedes desactivarla desde la gestión de categorías.')
        return redirect('catalogo:gestion_categorias')
    return render(request, 'catalogo/conf_eliminar_categoria.html', {'categoria': categoria})
