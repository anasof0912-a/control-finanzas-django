from decimal import Decimal, InvalidOperation
from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from .models import ConfiguracionIngreso, Bolsillo, Movimiento


def vista_registro(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            ConfiguracionIngreso.objects.create(usuario=usuario, ingreso_mensual=0)
            login(request, usuario)
            messages.success(request, f'¡Bienvenido/a, {usuario.username}! Tu cuenta fue creada.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Revisa los datos ingresados. Asegúrate de cumplir las reglas de la contraseña.')
    else:
        form = UserCreationForm()

    return render(request, 'finanzas/registro.html', {'form': form})


def vista_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            usuario = form.get_user()
            login(request, usuario)
            messages.success(request, f'¡Hola de nuevo, {usuario.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = AuthenticationForm()

    return render(request, 'finanzas/login.html', {'form': form})


def vista_logout(request):
    logout(request)
    messages.info(request, 'Has cerrado sesión correctamente.')
    return redirect('login')


@login_required
def vista_dashboard(request):
    config, _ = ConfiguracionIngreso.objects.get_or_create(usuario=request.user)
    hoy = timezone.localdate()

    # Filtros de periodo: 'mes' o 'anio'
    periodo = request.GET.get('periodo', 'mes')
    try:
        mes_seleccionado = int(request.GET.get('mes', hoy.month))
        anio_seleccionado = int(request.GET.get('anio', hoy.year))
    except ValueError:
        mes_seleccionado = hoy.month
        anio_seleccionado = hoy.year

    # Cálculos del ingreso según el periodo elegido
    proyeccion_anual = config.ingreso_mensual * Decimal('12')
    if periodo == 'anio':
        ingreso_periodo = proyeccion_anual
    else:
        periodo = 'mes'
        ingreso_periodo = config.ingreso_mensual

    # Consultar bolsillos del usuario y calcular el gasto real de cada tarjeta
    bolsillos = Bolsillo.objects.filter(usuario=request.user).order_by('id')
    tarjetas_bolsillos = []
    total_comprometido = Decimal('0')
    gasto_real_acumulado = Decimal('0')

    for bolsillo in bolsillos:
        if periodo == 'anio':
            presupuesto_periodo = bolsillo.presupuesto_mensual * Decimal('12')
            gastado = Movimiento.objects.filter(
                usuario=request.user,
                bolsillo=bolsillo,
                fecha__year=anio_seleccionado
            ).aggregate(total=Sum('monto'))['total'] or Decimal('0')
        else:
            presupuesto_periodo = bolsillo.presupuesto_mensual
            gastado = Movimiento.objects.filter(
                usuario=request.user,
                bolsillo=bolsillo,
                fecha__year=anio_seleccionado,
                fecha__month=mes_seleccionado
            ).aggregate(total=Sum('monto'))['total'] or Decimal('0')

        total_comprometido += presupuesto_periodo
        gasto_real_acumulado += gastado

        restante = presupuesto_periodo - gastado
        if presupuesto_periodo > 0:
            porcentaje_uso = round((gastado / presupuesto_periodo) * Decimal('100'), 1)
        else:
            porcentaje_uso = Decimal('0')

        # Color dinámico para la barra de progreso de Bootstrap
        if porcentaje_uso > 100:
            color_barra = 'bg-danger'
        elif porcentaje_uso >= 75:
            color_barra = 'bg-warning'
        else:
            color_barra = 'bg-success'

        tarjetas_bolsillos.append({
            'obj': bolsillo,
            'presupuesto_periodo': presupuesto_periodo,
            'gastado': gastado,
            'restante': restante,
            'porcentaje_uso': porcentaje_uso,
            'porcentaje_barra': min(porcentaje_uso, Decimal('100')),
            'excedido': gastado > presupuesto_periodo,
            'color_barra': color_barra,
        })

    # Indicadores generales del panel
    if ingreso_periodo > 0:
        porcentaje_comprometido = round((total_comprometido / ingreso_periodo) * Decimal('100'), 1)
    else:
        porcentaje_comprometido = Decimal('0')

    saldo_disponible = ingreso_periodo - gasto_real_acumulado
    saldo_libre_presupuesto = ingreso_periodo - total_comprometido

    # Historial de movimientos filtrados por el periodo seleccionado
    if periodo == 'anio':
        movimientos = Movimiento.objects.filter(
            usuario=request.user,
            fecha__year=anio_seleccionado
        ).select_related('bolsillo').order_by('-fecha', '-id')
    else:
        movimientos = Movimiento.objects.filter(
            usuario=request.user,
            fecha__year=anio_seleccionado,
            fecha__month=mes_seleccionado
        ).select_related('bolsillo').order_by('-fecha', '-id')

    meses = [
        (1, 'Enero'), (2, 'Febrero'), (3, 'Marzo'), (4, 'Abril'),
        (5, 'Mayo'), (6, 'Junio'), (7, 'Julio'), (8, 'Agosto'),
        (9, 'Septiembre'), (10, 'Octubre'), (11, 'Noviembre'), (12, 'Diciembre')
    ]
    anios = list(range(hoy.year - 2, hoy.year + 3))

    contexto = {
        'config': config,
        'periodo': periodo,
        'mes_seleccionado': mes_seleccionado,
        'anio_seleccionado': anio_seleccionado,
        'meses': meses,
        'anios': anios,
        'hoy': hoy,
        'ingreso_periodo': ingreso_periodo,
        'proyeccion_anual': proyeccion_anual,
        'total_comprometido': total_comprometido,
        'porcentaje_comprometido': porcentaje_comprometido,
        'gasto_real_acumulado': gasto_real_acumulado,
        'saldo_disponible': saldo_disponible,
        'saldo_libre_presupuesto': saldo_libre_presupuesto,
        'tarjetas_bolsillos': tarjetas_bolsillos,
        'movimientos': movimientos,
    }
    return render(request, 'finanzas/dashboard.html', contexto)


@login_required
def actualizar_ingreso(request):
    if request.method == 'POST':
        try:
            monto = Decimal(request.POST.get('ingreso_mensual', '0'))
            if monto < 0:
                raise InvalidOperation
            config, _ = ConfiguracionIngreso.objects.get_or_create(usuario=request.user)
            config.ingreso_mensual = monto
            config.save()
            messages.success(request, 'Ingreso mensual base actualizado correctamente.')
        except (InvalidOperation, TypeError):
            messages.error(request, 'Ingresa un monto válido para tu ingreso mensual.')
    return redirect('dashboard')


@login_required
def guardar_bolsillo(request):
    if request.method == 'POST':
        bolsillo_id = request.POST.get('bolsillo_id')
        nombre = request.POST.get('nombre', '').strip()
        frecuencia = request.POST.get('frecuencia', 'mensual')
        icono = request.POST.get('icono', 'bi-wallet2')

        try:
            monto_base = Decimal(request.POST.get('monto_base', '0'))
            if not nombre or monto_base <= 0:
                raise InvalidOperation

            if bolsillo_id:
                bolsillo = get_object_or_404(Bolsillo, id=bolsillo_id, usuario=request.user)
                bolsillo.nombre = nombre
                bolsillo.frecuencia = frecuencia
                bolsillo.monto_base = monto_base
                bolsillo.icono = icono
                bolsillo.save()
                messages.success(request, f'Bolsillo "{nombre}" actualizado.')
            else:
                Bolsillo.objects.create(
                    usuario=request.user,
                    nombre=nombre,
                    frecuencia=frecuencia,
                    monto_base=monto_base,
                    icono=icono
                )
                messages.success(request, f'Bolsillo "{nombre}" creado correctamente.')
        except (InvalidOperation, TypeError):
            messages.error(request, 'Verifica el nombre y que el presupuesto sea mayor a $0.')

    return redirect('dashboard')


@login_required
def eliminar_bolsillo(request, bolsillo_id):
    if request.method == 'POST':
        bolsillo = get_object_or_404(Bolsillo, id=bolsillo_id, usuario=request.user)
        nombre = bolsillo.nombre
        bolsillo.delete()
        messages.info(request, f'Se eliminó el bolsillo "{nombre}".')
    return redirect('dashboard')


@login_required
def registrar_gasto(request):
    if request.method == 'POST':
        bolsillo_id = request.POST.get('bolsillo_id')
        descripcion = request.POST.get('descripcion', '').strip() or 'Gasto registrado'
        fecha_str = request.POST.get('fecha')

        try:
            monto = Decimal(request.POST.get('monto', '0'))
            if monto <= 0:
                raise InvalidOperation

            bolsillo = get_object_or_404(Bolsillo, id=bolsillo_id, usuario=request.user)
            fecha_gasto = date.fromisoformat(fecha_str) if fecha_str else timezone.localdate()

            Movimiento.objects.create(
                usuario=request.user,
                bolsillo=bolsillo,
                descripcion=descripcion,
                monto=monto,
                fecha=fecha_gasto,
                creado_por_ia=False
            )

            # Verificar si el bolsillo superó su presupuesto mensual
            gastado_mes = Movimiento.objects.filter(
                usuario=request.user,
                bolsillo=bolsillo,
                fecha__year=fecha_gasto.year,
                fecha__month=fecha_gasto.month
            ).aggregate(total=Sum('monto'))['total'] or Decimal('0')

            if gastado_mes > bolsillo.presupuesto_mensual:
                messages.warning(
                    request,
                    f'¡Alerta! El bolsillo "{bolsillo.nombre}" superó su presupuesto mensual (${bolsillo.presupuesto_mensual:,.0f}).'
                )
            else:
                messages.success(request, f'Gasto de ${monto:,.0f} registrado en "{bolsillo.nombre}".')

        except (InvalidOperation, ValueError, TypeError):
            messages.error(request, 'Verifica los datos del gasto e intenta de nuevo.')

    return redirect('dashboard')


@login_required
def eliminar_gasto(request, movimiento_id):
    if request.method == 'POST':
        movimiento = get_object_or_404(Movimiento, id=movimiento_id, usuario=request.user)
        movimiento.delete()
        messages.info(request, 'Gasto eliminado del historial.')
    return redirect('dashboard')