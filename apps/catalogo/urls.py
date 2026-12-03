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
    path('consumo-api/', views.consumo_api, name='consumo_api'),
    path('<slug:slug>/', views.detalle, name='detalle'),
]
