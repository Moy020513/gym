# Sistema de Gestión de Gimnasio

Sistema completo para administrar clientes, pagos y asistencias de un gimnasio desarrollado con Django.

## Características

### Gestión de Clientes
- **Información Personal**: Nombre, apellidos, email, teléfono, fecha de nacimiento, dirección y foto
- **Tipos de Membresía**: Mensual, trimestral, semestral y anual
- **Estados**: Activo, inactivo, suspendido
- **Seguimiento de Pagos**: Fecha de último pago, próxima mensualidad y monto
- **Cálculo Automático**: Verifica si el cliente está al corriente y días hasta vencimiento

### Gestión de Pagos
- **Registro Completo**: Fecha, monto, método de pago (efectivo, tarjeta, transferencia)
- **Período de Vigencia**: Inicio y fin del período pagado
- **Número de Recibo**: Control de comprobantes
- **Actualización Automática**: Al registrar un pago, actualiza automáticamente la información del cliente

### Control de Asistencias
- **Registro de Entrada/Salida**: Fecha y hora de entrada y salida
- **Duración de Sesión**: Cálculo automático del tiempo en el gimnasio
- **Notas**: Campo adicional para observaciones

## Modelos de Datos

### Cliente
- Información personal completa
- Control de membresía y estado
- Tracking de pagos
- Propiedades calculadas (días de vencimiento, estado de pagos)

### Pago
- Relación con cliente
- Información del pago y método
- Período de vigencia
- Actualización automática del cliente al guardar

### AsistenciaGimnasio
- Registro de entradas y salidas
- Cálculo de duración de sesión
- Relación con cliente

## Instalación

1. **Crear y activar entorno virtual**:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

3. **Aplicar migraciones** (ya realizado):
```bash
python manage.py migrate
```

4. **Crear superusuario**:
```bash
python manage.py createsuperuser
```

5. **Iniciar servidor**:
```bash
python manage.py runserver
```

## Uso del Panel de Administración

1. Acceder a `http://localhost:8000/admin`
2. Iniciar sesión con las credenciales del superusuario
3. Gestionar clientes, pagos y asistencias desde el panel

### Panel de Clientes
- Lista completa con estado visual (badges de color)
- Indicadores de vencimiento (rojo si vencido, naranja si vence pronto)
- Búsqueda por nombre, apellidos, email o teléfono
- Filtros por estado, tipo de membresía y fecha de registro

### Panel de Pagos
- Registro rápido de pagos
- Cálculo automático de fecha de fin de vigencia
- Búsqueda por cliente o número de recibo
- Filtros por método de pago y fecha

### Panel de Asistencias
- Registro de entrada y salida
- Visualización de duración de sesión
- Historial completo por cliente

## Estructura del Proyecto

```
gym/
├── gimnasio/           # Configuración del proyecto
│   ├── settings.py     # Configuración (zona horaria: America/Mexico_City, idioma: es-mx)
│   ├── urls.py
│   └── wsgi.py
├── clientes/           # App de gestión de clientes
│   ├── models.py       # Modelos Cliente, Pago, AsistenciaGimnasio
│   ├── admin.py        # Configuración del panel de administración
│   └── migrations/
├── media/              # Archivos subidos (fotos de clientes)
├── manage.py
└── requirements.txt
```

## Dependencias

- Django 6.0
- psycopg2-binary (soporte PostgreSQL)
- python-dotenv (variables de entorno)
- Pillow (manejo de imágenes)

## Próximos Pasos

Para extender la funcionalidad, considera:

1. **Reportes**: Crear vistas con estadísticas de pagos, asistencias y membresías
2. **Notificaciones**: Sistema de alertas para pagos próximos a vencer
3. **API REST**: Implementar Django REST Framework para app móvil
4. **Dashboard**: Crear un dashboard con gráficas de métricas
5. **Códigos QR**: Sistema de check-in con códigos QR para clientes
6. **Planes de Entrenamiento**: Agregar módulo para rutinas personalizadas
7. **Facturación**: Sistema de generación de recibos y facturas

## Configuración Actual

- **Idioma**: Español (México)
- **Zona Horaria**: America/Mexico_City
- **Base de Datos**: SQLite (desarrollo) - Listo para PostgreSQL en producción
- **Archivos Estáticos**: `/static/`
- **Archivos Media**: `/media/`
