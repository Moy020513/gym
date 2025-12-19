from django import forms
from .models import Cliente, Pago, AsistenciaGimnasio


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            'nombre', 'apellidos', 'email', 'telefono', 
            'fecha_nacimiento', 'direccion', 'foto',
            'tipo_membresia', 'estado', 
            'fecha_ultimo_pago', 'fecha_proxima_mensualidad', 'monto_mensualidad',
            'notas'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del cliente'
            }),
            'apellidos': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellidos del cliente'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'correo@ejemplo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1234567890'
            }),
            'fecha_nacimiento': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'format': '%Y-%m-%d'
            }, format='%Y-%m-%d'),
            'direccion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Dirección del cliente',
                'rows': 3
            }),
            'foto': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'tipo_membresia': forms.Select(attrs={
                'class': 'form-select'
            }),
            'estado': forms.Select(attrs={
                'class': 'form-select'
            }),
            'fecha_ultimo_pago': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'format': '%Y-%m-%d'
            }, format='%Y-%m-%d'),
            'fecha_proxima_mensualidad': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'format': '%Y-%m-%d'
            }, format='%Y-%m-%d'),
            'monto_mensualidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'notas': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Notas adicionales sobre el cliente',
                'rows': 4
            }),
        }


class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = [
            'cliente', 'fecha_pago', 'monto', 'metodo_pago',
            'periodo_pagado', 'fecha_inicio_vigencia', 'fecha_fin_vigencia',
            'recibo_numero', 'notas'
        ]
        widgets = {
            'cliente': forms.Select(attrs={
                'class': 'form-select'
            }),
            'fecha_pago': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'format': '%Y-%m-%d'
            }, format='%Y-%m-%d'),
            'monto': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'metodo_pago': forms.Select(attrs={
                'class': 'form-select'
            }),
            'periodo_pagado': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enero 2025'
            }),
            'fecha_inicio_vigencia': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'format': '%Y-%m-%d'
            }, format='%Y-%m-%d'),
            'fecha_fin_vigencia': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'format': '%Y-%m-%d'
            }, format='%Y-%m-%d'),
            'recibo_numero': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de recibo (opcional)'
            }),
            'notas': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Notas adicionales',
                'rows': 3
            }),
        }


class AsistenciaForm(forms.ModelForm):
    class Meta:
        model = AsistenciaGimnasio
        fields = ['cliente', 'fecha_hora_entrada', 'fecha_hora_salida', 'notas']
        widgets = {
            'cliente': forms.Select(attrs={
                'class': 'form-select'
            }),
            'fecha_hora_entrada': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
                'format': '%Y-%m-%dT%H:%M'
            }, format='%Y-%m-%dT%H:%M'),
            'fecha_hora_salida': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
                'format': '%Y-%m-%dT%H:%M'
            }, format='%Y-%m-%dT%H:%M'),
            'notas': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Notas (opcional)',
                'rows': 3
            }),
        }
