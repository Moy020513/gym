from django.urls import path
from . import views

urlpatterns = [
    # Vistas principales
    path('', views.home, name='home'),
    
    # CRUD Cliente
    path('clientes/', views.clientes_lista, name='clientes_lista'),
    path('clientes/proximos/', views.clientes_proximos_vencer_lista, name='clientes_proximos_vencer_lista'),
    path('clientes/vencidos/', views.clientes_vencidos_lista, name='clientes_vencidos_lista'),
    path('clientes/crear/', views.ClienteCreateView.as_view(), name='cliente_crear'),
    path('clientes/<int:pk>/', views.cliente_detalle, name='cliente_detalle'),
    path('clientes/<int:pk>/editar/', views.ClienteUpdateView.as_view(), name='cliente_editar'),
    path('clientes/<int:pk>/eliminar/', views.ClienteDeleteView.as_view(), name='cliente_eliminar'),
    
    # CRUD Pago
    path('pagos/', views.pagos_lista, name='pagos_lista'),
    path('pagos/crear/', views.PagoCreateView.as_view(), name='pago_crear'),
    path('pagos/<int:pk>/editar/', views.PagoUpdateView.as_view(), name='pago_editar'),
    path('pagos/<int:pk>/eliminar/', views.PagoDeleteView.as_view(), name='pago_eliminar'),
    
    # CRUD Asistencia
    path('asistencias/', views.asistencias_lista, name='asistencias_lista'),
    path('asistencias/crear/', views.AsistenciaCreateView.as_view(), name='asistencia_crear'),
    path('asistencias/<int:pk>/editar/', views.AsistenciaUpdateView.as_view(), name='asistencia_editar'),
    path('asistencias/<int:pk>/eliminar/', views.AsistenciaDeleteView.as_view(), name='asistencia_eliminar'),
]

