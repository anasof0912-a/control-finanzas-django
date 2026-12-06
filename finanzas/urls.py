from django.urls import path
from . import views

urlpatterns = [
    path('', views.vista_dashboard, name='dashboard'),
    path('registro/', views.vista_registro, name='registro'),
    path('login/', views.vista_login, name='login'),
    path('logout/', views.vista_logout, name='logout'),
    path('ingreso/actualizar/', views.actualizar_ingreso, name='actualizar_ingreso'),
    path('bolsillo/guardar/', views.guardar_bolsillo, name='guardar_bolsillo'),
    path('bolsillo/eliminar/<int:bolsillo_id>/', views.eliminar_bolsillo, name='eliminar_bolsillo'),
    path('gasto/registrar/', views.registrar_gasto, name='registrar_gasto'),
    path('gasto/eliminar/<int:movimiento_id>/', views.eliminar_gasto, name='eliminar_gasto'),
]