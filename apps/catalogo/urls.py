from django.urls import path

from . import views

app_name = 'catalogo'

urlpatterns = [
    path('', views.lista, name='lista'),
    path('gestion/', views.gestion, name='gestion'),
    path('crear/', views.crear, name='crear'),
    path('editar/<int:id>/', views.editar, name='editar'),
    path('gestion/eliminar/<int:id>/', views.eliminar, name='eliminar'),
    path('api/productos/', views.lista_productos, name='api_lista'),
    path('api/productos/<int:pk>', views.detalle_producto, name='api_detalle'),
    path('api/auditoria-stock/', views.auditoria_stock, name='api_auditoria_stock'),
    path('consumo-api/', views.consumo_api, name='consumo_api'),
    path('auditoria-stock/', views.vista_auditoria_stock, name='vista_auditoria_stock'),
    path('categorias/', views.gestion_categorias, name='gestion_categorias'),
    path('categorias/crear/', views.crear_categoria, name='crear_categoria'),
    path('categorias/editar/<int:id>/', views.editar_categoria, name='editar_categoria'),
    path('categorias/desactivar/<int:id>/', views.desactivar_categoria, name='desactivar_categoria'),
    path('categorias/eliminar/<int:id>/', views.eliminar_categoria, name='eliminar_categoria'),
    path('<slug:slug>/', views.detalle, name='detalle'),
]
