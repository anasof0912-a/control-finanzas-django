# Control Finanzas

Sistema web de gestión financiera personal desarrollado con **Django 5** y **MySQL**, diseñado para organizar ingresos mensuales o quincenales, distribuir el presupuesto en bolsillos personalizados y registrar gastos reales.

## Funcionalidades principales

- **Autenticación de usuarios:** Registro, inicio y cierre de sesión con aislamiento de información por cada cuenta.
- **Configuración de ingresos:** Soporte para chequeo mensual y quincenal con cálculo automático del dinero disponible.
- **Gestión de bolsillos:** Creación de categorías de presupuesto (`Bolsillo`) para separar ahorros, obligaciones y gastos variables.
- **Control de movimientos:** Registro de gastos reales asociados a cada bolsillo con validación numérica exacta y actualización inmediata de saldos.
- **Interfaz responsiva:** Diseño limpio construido con Bootstrap 5, Bootstrap Icons y alertas interactivas mediante SweetAlert2.

## Tecnologías utilizadas

- **Backend:** Python 3, Django 5.0
- **Base de datos:** MySQL (`mysqlclient`)
- **Frontend:** HTML5, CSS3, Bootstrap 5, SweetAlert2

## Estructura del proyecto

```text
control-finanzas/
├── config/          # Configuración global del proyecto Django (settings, urls, wsgi)
├── finanzas/        # Aplicación principal (modelos, vistas, rutas y plantillas HTML)
├── .gitignore       # Exclusión de entorno virtual y archivos caché
├── manage.py        # Utilidad de línea de comandos de Django
└── requirements.txt # Dependencias del proyecto
