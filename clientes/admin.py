from django.contrib import admin
from django.utils.html import format_html
from .models import Cliente, Pago, AsistenciaGimnasio


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = [
        'nombre_completo', 
        'telefono', 
        'tipo_membresia', 
        'estado_badge',
        'fecha_proxima_mensualidad',
        'dias_hasta_vencimiento',
        'fecha_registro'
    ]
    list_filter = ['estado', 'tipo_membresia', 'fecha_registro']
    search_fields = ['nombre', 'apellidos', 'email', 'telefono']
    date_hierarchy = 'fecha_registro'
    ordering = ['-fecha_registro']
    
    fieldsets = (
        ('Información Personal', {
            'fields': ('nombre', 'apellidos', 'email', 'telefono', 'fecha_nacimiento', 'direccion', 'foto')
        }),
        ('Membresía', {
            'fields': ('fecha_registro', 'tipo_membresia', 'estado')
        }),
        ('Información de Pagos', {
            'fields': ('fecha_ultimo_pago', 'fecha_proxima_mensualidad', 'monto_mensualidad')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    
    def estado_badge(self, obj):
        colors = {
            'activo': 'green',
            'inactivo': 'gray',
            'suspendido': 'red'
        }
        color = colors.get(obj.estado, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_estado_display()
        )
    estado_badge.short_description = 'Estado'
    
    def dias_hasta_vencimiento(self, obj):
        dias = obj.dias_vencimiento
        if dias is None:
            return '-'
        
        if dias < 0:
            return format_html(
                '<span style="color: red; font-weight: bold;">Vencido hace {} días</span>',
                abs(dias)
            )
        elif dias <= 7:
            return format_html(
                '<span style="color: orange; font-weight: bold;">Vence en {} días</span>',
                dias
            )
        else:
            return format_html('<span style="color: green;">{} días</span>', dias)
    dias_hasta_vencimiento.short_description = 'Vencimiento'


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = [
        'recibo_numero',
        'cliente',
        'fecha_pago',
        'monto',
        'metodo_pago',
        'periodo_pagado',
        'fecha_inicio_vigencia',
        'fecha_fin_vigencia'
    ]
    list_filter = ['metodo_pago', 'fecha_pago']
    search_fields = ['cliente__nombre', 'cliente__apellidos', 'recibo_numero', 'periodo_pagado']
    date_hierarchy = 'fecha_pago'
    ordering = ['-fecha_pago']
    
    fieldsets = (
        ('Cliente', {
            'fields': ('cliente',)
        }),
        ('Información del Pago', {
            'fields': ('fecha_pago', 'monto', 'metodo_pago', 'recibo_numero')
        }),
        ('Vigencia', {
            'fields': ('periodo_pagado', 'fecha_inicio_vigencia', 'fecha_fin_vigencia')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['fecha_creacion']
    
    def save_model(self, request, obj, form, change):
        """Al guardar un pago, calcula automáticamente la fecha de fin de vigencia si no se proporciona"""
        if not obj.fecha_fin_vigencia and obj.cliente:
            obj.fecha_fin_vigencia = obj.cliente.calcular_proxima_mensualidad(obj.fecha_inicio_vigencia)
        super().save_model(request, obj, form, change)


@admin.register(AsistenciaGimnasio)
class AsistenciaGimnasioAdmin(admin.ModelAdmin):
    list_display = [
        'cliente',
        'fecha_hora_entrada',
        'fecha_hora_salida',
        'duracion_sesion'
    ]
    list_filter = ['fecha_hora_entrada']
    search_fields = ['cliente__nombre', 'cliente__apellidos']
    date_hierarchy = 'fecha_hora_entrada'
    ordering = ['-fecha_hora_entrada']
    
    fieldsets = (
        ('Cliente', {
            'fields': ('cliente',)
        }),
        ('Horarios', {
            'fields': ('fecha_hora_entrada', 'fecha_hora_salida')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
    )
    
    def duracion_sesion(self, obj):
        duracion = obj.duracion
        if duracion:
            return f"{duracion} minutos"
        return "En curso"
    duracion_sesion.short_description = 'Duración'
