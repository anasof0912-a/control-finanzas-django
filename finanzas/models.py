from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User


class ConfiguracionIngreso(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='configuracion_ingreso'
    )
    ingreso_mensual = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Ingreso de {self.usuario.username}: ${self.ingreso_mensual}"


class Bolsillo(models.Model):
    FRECUENCIAS = [
        ('semanal', 'Semanal'),
        ('mensual', 'Mensual'),
    ]

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bolsillos'
    )
    nombre = models.CharField(max_length=100)
    frecuencia = models.CharField(max_length=20, choices=FRECUENCIAS, default='mensual')
    monto_base = models.DecimalField(max_digits=12, decimal_places=2)
    presupuesto_mensual = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    icono = models.CharField(max_length=50, default='bi-wallet2')
    creado_en = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Si el presupuesto es semanal (ej. $15.000), calcula automáticamente el valor mensual ($60.000)
        monto = Decimal(str(self.monto_base))
        if self.frecuencia == 'semanal':
            self.presupuesto_mensual = monto * Decimal('4')
        else:
            self.presupuesto_mensual = monto
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} (${self.presupuesto_mensual}/mes)"


class Movimiento(models.Model):
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='movimientos'
    )
    bolsillo = models.ForeignKey(
        Bolsillo,
        on_delete=models.CASCADE,
        related_name='movimientos'
    )
    descripcion = models.CharField(max_length=200)
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    fecha = models.DateField()
    creado_por_ia = models.BooleanField(default=False)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.descripcion} - ${self.monto} ({self.bolsillo.nombre})"