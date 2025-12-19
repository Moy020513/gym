from django.db import models
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal


class Cliente(models.Model):
    """Modelo para representar un cliente/miembro del gimnasio"""
    
    ESTADO_CHOICES = [
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
        ('suspendido', 'Suspendido'),
    ]
    
    TIPO_MEMBRESIA_CHOICES = [
        ('mensual', 'Mensual'),
        ('trimestral', 'Trimestral'),
        ('semestral', 'Semestral'),
        ('anual', 'Anual'),
    ]
    
    # Información personal
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    apellidos = models.CharField(max_length=100, verbose_name='Apellidos')
    email = models.EmailField(unique=True, verbose_name='Correo Electrónico')
    telefono = models.CharField(max_length=15, verbose_name='Teléfono')
    fecha_nacimiento = models.DateField(verbose_name='Fecha de Nacimiento', null=True, blank=True)
    direccion = models.TextField(verbose_name='Dirección', blank=True)
    
    # Información de membresía
    fecha_registro = models.DateField(default=timezone.now, verbose_name='Fecha de Registro')
    tipo_membresia = models.CharField(
        max_length=20, 
        choices=TIPO_MEMBRESIA_CHOICES, 
        default='mensual',
        verbose_name='Tipo de Membresía'
    )
    estado = models.CharField(
        max_length=20, 
        choices=ESTADO_CHOICES, 
        default='activo',
        verbose_name='Estado'
    )
    
    # Información de pagos
    fecha_ultimo_pago = models.DateField(
        null=True, 
        blank=True,
        verbose_name='Fecha de Último Pago'
    )
    fecha_proxima_mensualidad = models.DateField(
        null=True, 
        blank=True,
        verbose_name='Fecha de Próxima Mensualidad'
    )
    monto_mensualidad = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name='Monto de Mensualidad'
    )
    
    # Información adicional
    notas = models.TextField(blank=True, verbose_name='Notas')
    foto = models.ImageField(upload_to='clientes/', null=True, blank=True, verbose_name='Foto')
    
    # Control de cambios
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Última Actualización')
    
    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['-fecha_registro']
    
    def __str__(self):
        return f"{self.nombre} {self.apellidos}"
    
    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellidos}"
    
    @property
    def esta_al_corriente(self):
        """Verifica si el cliente está al corriente con sus pagos"""
        if not self.fecha_proxima_mensualidad:
            return False
        return self.fecha_proxima_mensualidad >= timezone.now().date()
    
    @property
    def dias_vencimiento(self):
        """Calcula los días hasta el vencimiento (o días vencidos si es negativo)"""
        if not self.fecha_proxima_mensualidad:
            return None
        delta = self.fecha_proxima_mensualidad - timezone.now().date()
        return delta.days
    
    def calcular_proxima_mensualidad(self, fecha_pago=None):
        """Calcula la fecha de la próxima mensualidad basada en el tipo de membresía"""
        if fecha_pago is None:
            fecha_pago = timezone.now().date()
        
        dias_dict = {
            'mensual': 30,
            'trimestral': 90,
            'semestral': 180,
            'anual': 365,
        }
        
        dias = dias_dict.get(self.tipo_membresia, 30)
        return fecha_pago + timedelta(days=dias)


class Pago(models.Model):
    """Modelo para registrar los pagos de mensualidades"""
    
    METODO_PAGO_CHOICES = [
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('otro', 'Otro'),
    ]
    
    cliente = models.ForeignKey(
        Cliente, 
        on_delete=models.CASCADE, 
        related_name='pagos',
        verbose_name='Cliente'
    )
    fecha_pago = models.DateField(default=timezone.now, verbose_name='Fecha de Pago')
    monto = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Monto')
    metodo_pago = models.CharField(
        max_length=20, 
        choices=METODO_PAGO_CHOICES,
        default='efectivo',
        verbose_name='Método de Pago'
    )
    periodo_pagado = models.CharField(
        max_length=50, 
        verbose_name='Período Pagado',
        help_text='Ejemplo: Enero 2025, 1er Trimestre 2025'
    )
    fecha_inicio_vigencia = models.DateField(verbose_name='Inicio de Vigencia')
    fecha_fin_vigencia = models.DateField(verbose_name='Fin de Vigencia')
    
    notas = models.TextField(blank=True, verbose_name='Notas')
    recibo_numero = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name='Número de Recibo',
        null=True,
        blank=True
    )
    
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Registro')
    
    class Meta:
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
        ordering = ['-fecha_pago']
    
    def __str__(self):
        return f"Pago de {self.cliente.nombre_completo} - {self.fecha_pago} - ${self.monto}"
    
    def save(self, *args, **kwargs):
        """Al guardar, actualiza la información de pagos del cliente"""
        super().save(*args, **kwargs)
        
        # Actualizar la información del cliente
        self.cliente.fecha_ultimo_pago = self.fecha_pago
        self.cliente.fecha_proxima_mensualidad = self.fecha_fin_vigencia
        self.cliente.monto_mensualidad = self.monto
        self.cliente.save()


class AsistenciaGimnasio(models.Model):
    """Modelo para registrar las asistencias al gimnasio"""
    
    cliente = models.ForeignKey(
        Cliente, 
        on_delete=models.CASCADE, 
        related_name='asistencias',
        verbose_name='Cliente'
    )
    fecha_hora_entrada = models.DateTimeField(default=timezone.now, verbose_name='Fecha y Hora de Entrada')
    fecha_hora_salida = models.DateTimeField(null=True, blank=True, verbose_name='Fecha y Hora de Salida')
    notas = models.TextField(blank=True, verbose_name='Notas')
    
    class Meta:
        verbose_name = 'Asistencia'
        verbose_name_plural = 'Asistencias'
        ordering = ['-fecha_hora_entrada']
    
    def __str__(self):
        return f"{self.cliente.nombre_completo} - {self.fecha_hora_entrada.strftime('%d/%m/%Y %H:%M')}"
    
    @property
    def duracion(self):
        """Calcula la duración de la sesión en minutos"""
        if self.fecha_hora_salida:
            delta = self.fecha_hora_salida - self.fecha_hora_entrada
            return int(delta.total_seconds() / 60)
        return None
