from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import CreateView, UpdateView, DeleteView, ListView, DetailView
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.db.models import Subquery, OuterRef
from datetime import timedelta
from zoneinfo import ZoneInfo
from .models import Cliente, Pago, AsistenciaGimnasio
from . import forms


def home(request):
    """Vista del dashboard principal"""
    total_clientes = Cliente.objects.count()
    clientes_activos = Cliente.objects.filter(estado='activo').count()
    
    # Clientes con pagos vencidos
    hoy = timezone.now().date()
    vencidos_qs = Cliente.objects.filter(
        fecha_proxima_mensualidad__lt=hoy
    ).order_by('fecha_proxima_mensualidad')
    clientes_vencidos = vencidos_qs.count()
    
    # Asistencias de hoy
    asistencias_hoy = AsistenciaGimnasio.objects.filter(
        fecha_hora_entrada__date=hoy
    ).count()
    
    # Clientes próximos a vencer (top 5, sin limitar por rango)
    proximos_qs = Cliente.objects.filter(
        fecha_proxima_mensualidad__gte=hoy,
        estado='activo'
    ).order_by('fecha_proxima_mensualidad')
    clientes_proximos_vencer = proximos_qs[:5]
    hay_mas_proximos = proximos_qs.count() > 5
    
    # Clientes vencidos (top 5)
    clientes_vencidos_lista = vencidos_qs[:5]
    hay_mas_vencidos = clientes_vencidos > 5
    
    # Últimas asistencias
    ultimas_asistencias = AsistenciaGimnasio.objects.select_related('cliente').order_by('-fecha_hora_entrada')[:10]
    
    context = {
        'total_clientes': total_clientes,
        'clientes_activos': clientes_activos,
        'clientes_vencidos': clientes_vencidos,
        'asistencias_hoy': asistencias_hoy,
        'clientes_proximos_vencer': clientes_proximos_vencer,
        'clientes_vencidos_lista': clientes_vencidos_lista,
        'ultimas_asistencias': ultimas_asistencias,
        'hay_mas_proximos': hay_mas_proximos,
        'hay_mas_vencidos': hay_mas_vencidos,
    }
    
    return render(request, 'clientes/home.html', context)


def clientes_lista(request):
    """Vista de lista de clientes"""
    clientes = Cliente.objects.all().order_by('-fecha_registro')
    
    context = {
        'clientes': clientes,
    }
    
    return render(request, 'clientes/clientes_lista.html', context)


def cliente_detalle(request, pk):
    """Vista de detalle de un cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    pagos = Pago.objects.filter(cliente=cliente).order_by('-fecha_pago')
    asistencias = AsistenciaGimnasio.objects.filter(cliente=cliente).order_by('-fecha_hora_entrada')[:20]
    
    context = {
        'cliente': cliente,
        'pagos': pagos,
        'asistencias': asistencias,
    }
    
    return render(request, 'clientes/cliente_detalle.html', context)


def pagos_lista(request):
    """Vista de lista de pagos"""
    pagos = Pago.objects.select_related('cliente').order_by('-fecha_pago')
    
    context = {
        'pagos': pagos,
    }
    
    return render(request, 'clientes/pagos_lista.html', context)


def clientes_proximos_vencer_lista(request):
    """Lista completa de clientes con pago próximo a vencer"""
    hoy = timezone.now().date()
    clientes = Cliente.objects.filter(
        fecha_proxima_mensualidad__gte=hoy,
        estado='activo'
    ).order_by('fecha_proxima_mensualidad')

    context = {
        'clientes': clientes,
    }

    return render(request, 'clientes/clientes_proximos_vencer.html', context)


def clientes_vencidos_lista(request):
    """Lista completa de clientes con pago vencido"""
    hoy = timezone.now().date()
    clientes = Cliente.objects.filter(
        fecha_proxima_mensualidad__lt=hoy
    ).order_by('fecha_proxima_mensualidad')

    context = {
        'clientes': clientes,
    }

    return render(request, 'clientes/clientes_vencidos.html', context)


def asistencias_lista(request):
    """Vista de lista de asistencias"""
    asistencias = AsistenciaGimnasio.objects.select_related('cliente').order_by('-fecha_hora_entrada')
    
    context = {
        'asistencias': asistencias,
    }
    
    return render(request, 'clientes/asistencias_lista.html', context)


# CRUD de Cliente
class ClienteCreateView(SuccessMessageMixin, CreateView):
    model = Cliente
    form_class = forms.ClienteForm
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('clientes_lista')
    success_message = "Cliente creado exitosamente"


class ClienteUpdateView(SuccessMessageMixin, UpdateView):
    model = Cliente
    form_class = forms.ClienteForm
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('clientes_lista')
    success_message = "Cliente actualizado exitosamente"
    
    def get_initial(self):
        initial = super().get_initial()
        # Formatear fechas para el input type="date"
        if self.object.fecha_nacimiento:
            initial['fecha_nacimiento'] = self.object.fecha_nacimiento.strftime('%Y-%m-%d')
        if self.object.fecha_ultimo_pago:
            initial['fecha_ultimo_pago'] = self.object.fecha_ultimo_pago.strftime('%Y-%m-%d')
        if self.object.fecha_proxima_mensualidad:
            initial['fecha_proxima_mensualidad'] = self.object.fecha_proxima_mensualidad.strftime('%Y-%m-%d')
        return initial


class ClienteDeleteView(SuccessMessageMixin, DeleteView):
    model = Cliente
    template_name = 'clientes/confirmar_eliminar.html'
    success_url = reverse_lazy('clientes_lista')
    success_message = "Cliente eliminado exitosamente"


# CRUD de Pago
class PagoCreateView(SuccessMessageMixin, CreateView):
    model = Pago
    form_class = forms.PagoForm
    template_name = 'clientes/pago_form.html'
    success_message = "Pago registrado exitosamente"
    
    def get_initial(self):
        initial = super().get_initial()
        cliente_id = self.request.GET.get('cliente')
        if cliente_id:
            cliente = Cliente.objects.get(pk=cliente_id)
            initial['cliente'] = cliente
            # Prellenar campos del pago basados en el cliente
            hoy = timezone.now().date()
            initial['fecha_pago'] = hoy.strftime('%Y-%m-%d')
            initial['monto'] = cliente.monto_mensualidad
            # Vigencia sugerida: desde hoy hasta siguiente mensualidad según membresía
            inicio_vigencia = hoy
            fin_vigencia = cliente.calcular_proxima_mensualidad(hoy)
            initial['fecha_inicio_vigencia'] = inicio_vigencia.strftime('%Y-%m-%d')
            initial['fecha_fin_vigencia'] = fin_vigencia.strftime('%Y-%m-%d')
            # Prefijar período con el último pago registrado
            ultimo_pago = Pago.objects.filter(cliente=cliente).order_by('-fecha_pago').first()
            if ultimo_pago and ultimo_pago.periodo_pagado:
                initial['periodo_pagado'] = ultimo_pago.periodo_pagado
        return initial
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        cliente_id = self.request.GET.get('cliente')
        if cliente_id and self.request.method == 'POST':
            if 'cliente' not in self.request.POST:
                post = self.request.POST.copy()
                post['cliente'] = cliente_id
                self.request.POST = post
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cliente_id = self.request.GET.get('cliente')
        if cliente_id:
            try:
                context['cliente_seleccionado'] = Cliente.objects.get(pk=cliente_id)
            except Cliente.DoesNotExist:
                context['cliente_seleccionado'] = None
        # Mapear último período y vigencia de cada cliente para autocompletar en el formulario
        ultimo_pago_qs = Pago.objects.filter(cliente=OuterRef('pk')).order_by('-fecha_pago')
        clientes_con_ultimo = Cliente.objects.annotate(
            ultimo_periodo=Subquery(ultimo_pago_qs.values('periodo_pagado')[:1]),
            ultima_fin_vigencia=Subquery(ultimo_pago_qs.values('fecha_fin_vigencia')[:1])
        ).values('id', 'ultimo_periodo', 'ultima_fin_vigencia')
        context['clientes_ultimo_pago'] = {
            c['id']: {
                'periodo': c['ultimo_periodo'],
                'fin_vigencia': c['ultima_fin_vigencia'],
            }
            for c in clientes_con_ultimo
        }
        return context

    def get_success_url(self):
        cliente_id = self.request.GET.get('cliente') or getattr(self.object, 'cliente_id', None)
        if cliente_id:
            return reverse_lazy('cliente_detalle', kwargs={'pk': cliente_id})
        return reverse_lazy('pagos_lista')


class PagoUpdateView(SuccessMessageMixin, UpdateView):
    model = Pago
    form_class = forms.PagoForm
    template_name = 'clientes/pago_form.html'
    success_message = "Pago actualizado exitosamente"
    
    def get_initial(self):
        initial = super().get_initial()
        # Formatear fechas para el input type="date"
        if self.object.fecha_pago:
            initial['fecha_pago'] = self.object.fecha_pago.strftime('%Y-%m-%d')
        if self.object.fecha_inicio_vigencia:
            initial['fecha_inicio_vigencia'] = self.object.fecha_inicio_vigencia.strftime('%Y-%m-%d')
        if self.object.fecha_fin_vigencia:
            initial['fecha_fin_vigencia'] = self.object.fecha_fin_vigencia.strftime('%Y-%m-%d')
        return initial

    def get_success_url(self):
        cliente_id = self.request.GET.get('cliente') or getattr(self.object, 'cliente_id', None)
        if cliente_id:
            return reverse_lazy('cliente_detalle', kwargs={'pk': cliente_id})
        return reverse_lazy('pagos_lista')


class PagoDeleteView(SuccessMessageMixin, DeleteView):
    model = Pago
    template_name = 'clientes/confirmar_eliminar.html'
    success_url = reverse_lazy('pagos_lista')
    success_message = "Pago eliminado exitosamente"


# CRUD de Asistencia
class AsistenciaCreateView(SuccessMessageMixin, CreateView):
    model = AsistenciaGimnasio
    form_class = forms.AsistenciaForm
    template_name = 'clientes/asistencia_form.html'
    success_message = "Asistencia registrada exitosamente"
    
    def get_initial(self):
        initial = super().get_initial()
        cliente_id = self.request.GET.get('cliente')
        if cliente_id:
            initial['cliente'] = Cliente.objects.get(pk=cliente_id)
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        cliente_id = self.request.GET.get('cliente')
        if cliente_id and self.request.method == 'POST':
            if 'cliente' not in self.request.POST:
                post = self.request.POST.copy()
                post['cliente'] = cliente_id
                self.request.POST = post
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cliente_id = self.request.GET.get('cliente')
        if cliente_id:
            try:
                context['cliente_seleccionado'] = Cliente.objects.get(pk=cliente_id)
            except Cliente.DoesNotExist:
                context['cliente_seleccionado'] = None
        return context

    def get_success_url(self):
        cliente_id = self.request.GET.get('cliente') or getattr(self.object, 'cliente_id', None)
        if cliente_id:
            return reverse_lazy('cliente_detalle', kwargs={'pk': cliente_id})
        return reverse_lazy('asistencias_lista')


class AsistenciaUpdateView(SuccessMessageMixin, UpdateView):
    model = AsistenciaGimnasio
    form_class = forms.AsistenciaForm
    template_name = 'clientes/asistencia_form.html'
    success_message = "Asistencia actualizada exitosamente"
    
    def get_initial(self):
        initial = super().get_initial()
        # Convertir a zona horaria de México antes de formatear
        mexico_tz = ZoneInfo('America/Mexico_City')
        
        if self.object.fecha_hora_entrada:
            # Convertir de UTC a hora de México
            fecha_entrada_local = self.object.fecha_hora_entrada.astimezone(mexico_tz)
            initial['fecha_hora_entrada'] = fecha_entrada_local.strftime('%Y-%m-%dT%H:%M')
        
        if self.object.fecha_hora_salida:
            # Convertir de UTC a hora de México
            fecha_salida_local = self.object.fecha_hora_salida.astimezone(mexico_tz)
            initial['fecha_hora_salida'] = fecha_salida_local.strftime('%Y-%m-%dT%H:%M')
        
        return initial

    def get_success_url(self):
        cliente_id = self.request.GET.get('cliente') or getattr(self.object, 'cliente_id', None)
        if cliente_id:
            return reverse_lazy('cliente_detalle', kwargs={'pk': cliente_id})
        return reverse_lazy('asistencias_lista')


class AsistenciaDeleteView(SuccessMessageMixin, DeleteView):
    model = AsistenciaGimnasio
    template_name = 'clientes/confirmar_eliminar.html'
    success_url = reverse_lazy('asistencias_lista')
    success_message = "Asistencia eliminada exitosamente"
