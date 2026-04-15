from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from academicos import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('panel/', views.panel, name='panel'),
    path('estudiantes/', views.gestion_estudiantes, name='gestion_estudiantes'),
    path('docentes/', views.gestion_docentes, name='gestion_docentes'),
    path('mis-notas/', views.mis_notas, name='mis_notas'),
    path('estadisticas/', views.estadisticas, name='estadisticas'),
    path('api/estadisticas-completas/', views.api_estadisticas, name='api_estadisticas'),
    path('calificaciones/', views.calificaciones_lista, name='calificaciones_lista'),
    path('calificaciones/<int:materia_id>/', views.calificaciones, name='calificaciones'),
    path('asignar-materias/', views.asignar_materias, name='asignar_materias'),
    path('desasignar-materia/<int:materia_id>/', views.desasignar_materia, name='desasignar_materia'),
    path('crear-materia/', views.crear_materia, name='crear_materia'),
    # NUEVAS URLs
    path('reporte-estudiantes/', views.reporte_estudiantes, name='reporte_estudiantes'),
    path('reporte-docentes/', views.reporte_docentes, name='reporte_docentes'),
    path('paralelos/', views.gestion_paralelos, name='gestion_paralelos'),
    path('crear-paralelos-iniciales/', views.crear_paralelos_iniciales, name='crear_paralelos_iniciales'),
    path('calendario/', views.calendario_actividades, name='calendario_actividades'),
    path('eliminar-actividad/<int:actividad_id>/', views.eliminar_actividad, name='eliminar_actividad'),
    path('asignar-estudiante-materia/', views.asignar_estudiante_materia, name='asignar_estudiante_materia'),
    path('', lambda request: redirect('panel') if request.user.is_authenticated else redirect('login'), name='home'),
    path('asignar-docente-paralelo/', views.asignar_docente_paralelo, name='asignar_docente_paralelo'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)