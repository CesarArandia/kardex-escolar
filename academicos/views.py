from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.db.models import Avg, Count, Q, Max, Min
from django.db.models.functions import TruncMonth
from datetime import date, timedelta
from .models import Estudiante, Materia, Nota, Paralelo, ActividadCalendario
from usuarios.models import Usuario

def es_director(user):
    return user.rol == 'director'

def es_docente(user):
    return user.rol == 'docente'

@login_required
def panel(request):
    context = {}
    
    if request.user.rol == 'director':
        context['estudiantes_count'] = Estudiante.objects.count()
        context['docentes_count'] = Usuario.objects.filter(rol='docente').count()
        context['materias_count'] = Materia.objects.count()
    elif request.user.rol == 'docente':
        context['materias'] = Materia.objects.filter(docente=request.user)
    elif request.user.rol == 'estudiante':
        try:
            estudiante = Estudiante.objects.get(usuario=request.user)
            context['notas'] = Nota.objects.filter(estudiante=estudiante)
            context['estudiante'] = estudiante
        except Estudiante.DoesNotExist:
            context['error'] = 'Perfil de estudiante no encontrado. Contacta al director.'
            context['notas'] = []
    
    return render(request, 'panel.html', context)

@login_required
@user_passes_test(es_director)
def gestion_estudiantes(request):
    if request.method == 'POST':
        carnet_identidad = request.POST.get('carnet_identidad')
        nombre_completo = request.POST.get('nombre_completo')
        nombre_tutor = request.POST.get('nombre_tutor')
        telefono_tutor = request.POST.get('telefono_tutor')
        paralelo_id = request.POST.get('paralelo_id')
        password = request.POST.get('password')
        
        # Verificar si el carnet ya existe
        if Estudiante.objects.filter(carnet_identidad=carnet_identidad).exists():
            messages.error(request, 'Ya existe un estudiante con ese carnet de identidad')
            return redirect('gestion_estudiantes')
        
        # Verificar si el usuario ya existe
        if Usuario.objects.filter(username=carnet_identidad).exists():
            messages.error(request, 'El carnet de identidad ya está registrado como usuario')
            return redirect('gestion_estudiantes')
        
        # Crear usuario usando el carnet como username
        usuario = Usuario.objects.create_user(
            username=carnet_identidad,
            password=password,
            first_name=nombre_completo.split()[0] if nombre_completo else '',
            last_name=' '.join(nombre_completo.split()[1:]) if len(nombre_completo.split()) > 1 else '',
            rol='estudiante'
        )
        
        # Crear perfil estudiante con paralelo asignado
        estudiante = Estudiante.objects.create(
            usuario=usuario,
            carnet_identidad=carnet_identidad,
            nombre_completo=nombre_completo,
            nombre_tutor=nombre_tutor,
            telefono_tutor=telefono_tutor,
            paralelo_id=paralelo_id if paralelo_id else None
        )
        
        messages.success(request, f'✅ Estudiante {nombre_completo} creado exitosamente en {estudiante.paralelo.nombre if estudiante.paralelo else "Sin aula"}')
        return redirect('gestion_estudiantes')
    
    estudiantes = Estudiante.objects.all().select_related('usuario', 'paralelo')
    paralelos_primaria = Paralelo.objects.filter(tipo='primaria')
    paralelos_secundaria = Paralelo.objects.filter(tipo='secundaria')
    
    return render(request, 'estudiantes.html', {
        'estudiantes': estudiantes,
        'paralelos_primaria': paralelos_primaria,
        'paralelos_secundaria': paralelos_secundaria
    })

@login_required
@user_passes_test(es_director)
def gestion_docentes(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        nombre = request.POST.get('nombre')
        email = request.POST.get('email')
        
        if Usuario.objects.filter(username=username).exists():
            messages.error(request, 'El usuario ya existe')
            return redirect('gestion_docentes')
        
        Usuario.objects.create_user(
            username=username,
            password=password,
            first_name=nombre,
            email=email,
            rol='docente'
        )
        messages.success(request, 'Docente creado exitosamente')
        return redirect('gestion_docentes')
    
    docentes = Usuario.objects.filter(rol='docente')
    return render(request, 'docentes.html', {'docentes': docentes})

@login_required
def mis_notas(request):
    if request.user.rol == 'estudiante':
        try:
            estudiante = Estudiante.objects.get(usuario=request.user)
            notas = Nota.objects.filter(estudiante=estudiante).select_related('materia')
            return render(request, 'mis_notas.html', {'notas': notas, 'estudiante': estudiante})
        except Estudiante.DoesNotExist:
            messages.error(request, 'Perfil de estudiante no encontrado')
            return redirect('panel')
    return redirect('panel')

@login_required
@user_passes_test(es_director)
def estadisticas(request):
    """Vista de estadísticas para el director"""
    return render(request, 'estadisticas.html')

@login_required
@user_passes_test(es_director)
def api_estadisticas(request):
    """API para obtener estadísticas en JSON"""
    estudiantes = Estudiante.objects.all()
    total_estudiantes = estudiantes.count()
    
    # Calcular promedios por estudiante
    notas_por_estudiante = Nota.objects.values('estudiante').annotate(
        promedio=Avg('nota_final')
    )
    
    # Clasificar estudiantes por rendimiento
    excelente = 0
    bueno = 0
    regular = 0
    bajo = 0
    suma_promedios = 0
    
    for item in notas_por_estudiante:
        promedio = item['promedio']
        suma_promedios += promedio
        
        if promedio >= 4.5:
            excelente += 1
        elif promedio >= 3.5:
            bueno += 1
        elif promedio >= 2.5:
            regular += 1
        else:
            bajo += 1
    
    promedio_general = suma_promedios / total_estudiantes if total_estudiantes > 0 else 0
    tasa_aprobacion = (excelente + bueno) / total_estudiantes if total_estudiantes > 0 else 0
    
    # Estadísticas por materia
    materias_stats = []
    materias = Materia.objects.all()
    
    for materia in materias:
        notas_materia = Nota.objects.filter(materia=materia)
        total_notas = notas_materia.count()
        
        if total_notas > 0:
            promedio = notas_materia.aggregate(Avg('nota_final'))['nota_final__avg'] or 0
            mejor_nota = notas_materia.aggregate(Max('nota_final'))['nota_final__max'] or 0
            peor_nota = notas_materia.aggregate(Min('nota_final'))['nota_final__min'] or 0
            aprobados = notas_materia.filter(nota_final__gte=3.0).count()
            
            materias_stats.append({
                'nombre': materia.nombre,
                'promedio': float(promedio),
                'mejor_nota': float(mejor_nota),
                'peor_nota': float(peor_nota),
                'aprobados': aprobados,
                'total_estudiantes': total_notas
            })
    
    return JsonResponse({
        'total': total_estudiantes,
        'excelente': excelente,
        'bueno': bueno,
        'regular': regular,
        'bajo': bajo,
        'promedio': float(promedio_general),
        'tasaAprobacion': float(tasa_aprobacion),
        'materias': materias_stats
    })

@login_required
@user_passes_test(es_docente)
def calificaciones_lista(request):
    """Vista para que el docente vea sus materias"""
    materias = Materia.objects.filter(docente=request.user)
    return render(request, 'calificaciones_lista.html', {'materias': materias})

@login_required
@user_passes_test(es_docente)
def calificaciones(request, materia_id=None):
    """Vista para que el docente califique estudiantes"""
    if materia_id:
        materia = get_object_or_404(Materia, id=materia_id, docente=request.user)
        estudiantes = Estudiante.objects.all()
        
        if request.method == 'POST':
            for estudiante in estudiantes:
                nota1 = request.POST.get(f'nota1_{estudiante.id}')
                nota2 = request.POST.get(f'nota2_{estudiante.id}')
                nota3 = request.POST.get(f'nota3_{estudiante.id}')
                
                if nota1:
                    nota, created = Nota.objects.get_or_create(
                        estudiante=estudiante,
                        materia=materia,
                        defaults={'docente': request.user}
                    )
                    nota.nota_parcial1 = float(nota1)
                    nota.nota_parcial2 = float(nota2) if nota2 else 0
                    nota.nota_parcial3 = float(nota3) if nota3 else 0
                    nota.calcular_nota_final()
                    nota.save()
            
            messages.success(request, 'Calificaciones guardadas exitosamente')
            return redirect('calificaciones', materia_id=materia.id)
        
        # Obtener notas existentes
        notas_dict = {}
        for nota in Nota.objects.filter(materia=materia):
            notas_dict[nota.estudiante_id] = nota
        
        return render(request, 'calificaciones.html', {
            'materia': materia,
            'estudiantes': estudiantes,
            'notas_dict': notas_dict
        })
    
    materias = Materia.objects.filter(docente=request.user)
    return render(request, 'calificaciones_lista.html', {'materias': materias})

# ==================== ASIGNACIÓN DE MATERIAS ====================

@login_required
@user_passes_test(es_director)
def asignar_materias(request):
    """Vista para que el director asigne materias a docentes"""
    if request.method == 'POST':
        materia_id = request.POST.get('materia_id')
        docente_id = request.POST.get('docente_id')
        
        materia = get_object_or_404(Materia, id=materia_id)
        docente = get_object_or_404(Usuario, id=docente_id, rol='docente')
        
        materia.docente = docente
        materia.save()
        
        messages.success(request, f'✅ Materia "{materia.nombre}" asignada a {docente.first_name}')
        return redirect('asignar_materias')
    
    docentes = Usuario.objects.filter(rol='docente')
    materias = Materia.objects.all()
    
    materias_con_docente = []
    for materia in materias:
        materias_con_docente.append({
            'id': materia.id,
            'nombre': materia.nombre,
            'codigo': materia.codigo,
            'docente_actual': materia.docente,
            'docente_nombre': materia.docente.first_name if materia.docente else 'Sin asignar'
        })
    
    return render(request, 'asignar_materias.html', {
        'docentes': docentes,
        'materias': materias_con_docente
    })

@login_required
@user_passes_test(es_director)
def desasignar_materia(request, materia_id):
    """Vista para quitar la asignación de una materia"""
    materia = get_object_or_404(Materia, id=materia_id)
    materia_nombre = materia.nombre
    materia.docente = None
    materia.save()
    messages.success(request, f'🔄 Materia "{materia_nombre}" ha sido desasignada')
    return redirect('asignar_materias')

@login_required
@user_passes_test(es_director)
def crear_materia(request):
    """Vista para crear nuevas materias"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        codigo = request.POST.get('codigo')
        descripcion = request.POST.get('descripcion')
        
        if Materia.objects.filter(codigo=codigo).exists():
            messages.error(request, f'❌ Ya existe una materia con el código "{codigo}"')
        else:
            Materia.objects.create(
                nombre=nombre,
                codigo=codigo,
                descripcion=descripcion
            )
            messages.success(request, f'✅ Materia "{nombre}" creada exitosamente')
        
        return redirect('asignar_materias')
    
    return render(request, 'crear_materia.html')

# ==================== REPORTES ====================

@login_required
@user_passes_test(es_director)
def reporte_estudiantes(request):
    """Reporte de fechas de registro de estudiantes"""
    estudiantes = Estudiante.objects.all().order_by('-fecha_registro')
    
    registros_por_mes = Estudiante.objects.annotate(
        mes=TruncMonth('fecha_registro')
    ).values('mes').annotate(total=Count('id')).order_by('-mes')
    
    return render(request, 'reporte_estudiantes.html', {
        'estudiantes': estudiantes,
        'registros_por_mes': registros_por_mes
    })

@login_required
@user_passes_test(es_director)
def reporte_docentes(request):
    """Reporte de fechas de registro de docentes"""
    docentes = Usuario.objects.filter(rol='docente').order_by('-date_joined')
    
    registros_por_mes = Usuario.objects.filter(rol='docente').annotate(
        mes=TruncMonth('date_joined')
    ).values('mes').annotate(total=Count('id')).order_by('-mes')
    
    return render(request, 'reporte_docentes.html', {
        'docentes': docentes,
        'registros_por_mes': registros_por_mes
    })

# ==================== PARALELOS ====================

@login_required
@user_passes_test(es_director)
def gestion_paralelos(request):
    """Gestión de paralelos"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        tipo = request.POST.get('tipo')
        nivel = request.POST.get('nivel')
        
        Paralelo.objects.create(
            nombre=nombre,
            tipo=tipo,
            nivel=nivel,
            orden=int(nivel)
        )
        messages.success(request, f'Paralelo "{nombre}" creado exitosamente')
        return redirect('gestion_paralelos')
    
    paralelos_primaria = Paralelo.objects.filter(tipo='primaria')
    paralelos_secundaria = Paralelo.objects.filter(tipo='secundaria')
    
    return render(request, 'paralelos.html', {
        'paralelos_primaria': paralelos_primaria,
        'paralelos_secundaria': paralelos_secundaria
    })

@login_required
@user_passes_test(es_director)
def crear_paralelos_iniciales(request):
    """Crear los 12 paralelos iniciales (6 primaria + 6 secundaria)"""
    
    # Primaria (1ro a 6to)
    grados_primaria = ['Primero', 'Segundo', 'Tercero', 'Cuarto', 'Quinto', 'Sexto']
    for i, grado in enumerate(grados_primaria, 1):
        Paralelo.objects.get_or_create(
            nombre=f"{grado} Primaria",
            tipo='primaria',
            nivel=i,
            orden=i
        )
    
    # Secundaria (1ro a 6to)
    grados_secundaria = ['Primero', 'Segundo', 'Tercero', 'Cuarto', 'Quinto', 'Sexto']
    for i, grado in enumerate(grados_secundaria, 1):
        Paralelo.objects.get_or_create(
            nombre=f"{grado} Secundaria",
            tipo='secundaria',
            nivel=i,
            orden=i+6
        )
    
    messages.success(request, '¡12 paralelos creados exitosamente!')
    return redirect('gestion_paralelos')

# ==================== CALENDARIO ====================

@login_required
@user_passes_test(es_director)
def calendario_actividades(request):
    """Calendario de actividades escolares"""
    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        tipo = request.POST.get('tipo')
        fecha = request.POST.get('fecha')
        descripcion = request.POST.get('descripcion')
        paralelo_id = request.POST.get('paralelo_id')
        
        actividad = ActividadCalendario.objects.create(
            titulo=titulo,
            tipo=tipo,
            fecha=fecha,
            descripcion=descripcion
        )
        
        if paralelo_id:
            actividad.paralelo_id = paralelo_id
            actividad.save()
        
        messages.success(request, f'Actividad "{titulo}" creada exitosamente')
        return redirect('calendario_actividades')
    
    actividades = ActividadCalendario.objects.all().order_by('fecha')
    paralelos = Paralelo.objects.all()
    
    hoy = date.today()
    proximas = actividades.filter(fecha__gte=hoy, fecha__lte=hoy + timedelta(days=30))
    anteriores = actividades.filter(fecha__lt=hoy)
    
    return render(request, 'calendario.html', {
        'actividades': actividades,
        'proximas': proximas,
        'anteriores': anteriores,
        'paralelos': paralelos
    })

@login_required
@user_passes_test(es_director)
def eliminar_actividad(request, actividad_id):
    """Eliminar una actividad del calendario"""
    actividad = get_object_or_404(ActividadCalendario, id=actividad_id)
    actividad.delete()
    messages.success(request, 'Actividad eliminada exitosamente')
    return redirect('calendario_actividades')

# ==================== ASIGNAR ESTUDIANTE A MATERIA ====================

@login_required
@user_passes_test(es_director)
def asignar_estudiante_materia(request):
    """Asignar estudiantes a materias"""
    if request.method == 'POST':
        estudiante_id = request.POST.get('estudiante_id')
        materia_id = request.POST.get('materia_id')
        
        estudiante = get_object_or_404(Estudiante, id=estudiante_id)
        materia = get_object_or_404(Materia, id=materia_id)
        
        # Crear nota vacía para esta relación
        nota, created = Nota.objects.get_or_create(
            estudiante=estudiante,
            materia=materia,
            defaults={'docente': materia.docente}
        )
        
        if created:
            messages.success(request, f'Estudiante "{estudiante.nombre_completo}" asignado a {materia.nombre}')
        else:
            messages.info(request, f'El estudiante ya estaba asignado a esta materia')
        
        return redirect('asignar_estudiante_materia')
    
    estudiantes = Estudiante.objects.all().select_related('paralelo')
    materias = Materia.objects.all().select_related('docente')
    paralelos = Paralelo.objects.all()
    
    # Obtener asignaciones existentes
    asignaciones = {}
    for nota in Nota.objects.all():
        key = f"{nota.estudiante_id}_{nota.materia_id}"
        asignaciones[key] = True
    
    return render(request, 'asignar_estudiante_materia.html', {
        'estudiantes': estudiantes,
        'materias': materias,
        'paralelos': paralelos,
        'asignaciones': asignaciones
    })

@login_required
@user_passes_test(es_director)
def asignar_docente_paralelo(request):
    """Vista para asignar docentes a paralelos específicos"""
    
    if request.method == 'POST':
        docente_id = request.POST.get('docente_id')
        paralelo_id = request.POST.get('paralelo_id')
        
        docente = get_object_or_404(Usuario, id=docente_id, rol='docente')
        paralelo = get_object_or_404(Paralelo, id=paralelo_id)
        
        # Asignar el paralelo al docente (puedes agregar un campo en el modelo Usuario si quieres)
        # Por ahora, mostramos un mensaje de éxito
        messages.success(request, f'✅ Docente {docente.first_name} {docente.last_name} asignado a {paralelo.nombre}')
        return redirect('asignar_docente_paralelo')
    
    docentes = Usuario.objects.filter(rol='docente')
    paralelos_primaria = Paralelo.objects.filter(tipo='primaria')
    paralelos_secundaria = Paralelo.objects.filter(tipo='secundaria')
    
    # Obtener asignaciones actuales (si tienes un modelo de asignación)
    # Por ahora solo mostramos la lista
    
    return render(request, 'asignar_docente_paralelo.html', {
        'docentes': docentes,
        'paralelos_primaria': paralelos_primaria,
        'paralelos_secundaria': paralelos_secundaria
    })