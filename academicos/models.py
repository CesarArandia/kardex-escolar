from django.db import models
from usuarios.models import Usuario
from datetime import date

class Paralelo(models.Model):
    TIPOS = (
        ('primaria', 'Primaria'),
        ('secundaria', 'Secundaria'),
    )
    
    nombre = models.CharField(max_length=20)  # Ej: 1ro Primaria, 2do Secundaria
    tipo = models.CharField(max_length=20, choices=TIPOS)
    nivel = models.IntegerField()  # 1-6
    orden = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.nombre} - {self.get_tipo_display()}"
    
    class Meta:
        ordering = ['tipo', 'nivel']
        verbose_name = 'Paralelo'
        verbose_name_plural = 'Paralelos'

class Materia(models.Model):
    nombre = models.CharField(max_length=100)
    codigo = models.CharField(max_length=20, unique=True)
    descripcion = models.TextField(blank=True)
    docente = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'rol': 'docente'})
    paralelo = models.ForeignKey(Paralelo, on_delete=models.SET_NULL, null=True, blank=True, related_name='materias')
    
    def __str__(self):
        return f"{self.nombre} ({self.codigo}) - {self.paralelo.nombre if self.paralelo else 'Sin aula'}"

class Estudiante(models.Model):
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='perfil_estudiante')
    carnet_identidad = models.CharField(max_length=8, unique=True)
    nombre_completo = models.CharField(max_length=200)
    nombre_tutor = models.CharField(max_length=200, blank=True)
    telefono_tutor = models.CharField(max_length=20, blank=True)
    paralelo = models.ForeignKey(Paralelo, on_delete=models.SET_NULL, null=True, blank=True, related_name='estudiantes')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.nombre_completo} - CI: {self.carnet_identidad} - Aula: {self.paralelo.nombre if self.paralelo else 'Sin asignar'}"

class Nota(models.Model):
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name='notas')
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, related_name='notas')
    docente = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, limit_choices_to={'rol': 'docente'})
    
    nota_parcial1 = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    nota_parcial2 = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    nota_parcial3 = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    nota_final = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    
    observacion = models.TextField(blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    def calcular_nota_final(self):
        if self.nota_parcial1 and self.nota_parcial2 and self.nota_parcial3:
            self.nota_final = (self.nota_parcial1 + self.nota_parcial2 + self.nota_parcial3) / 3
            self.save()
    
    def __str__(self):
        return f"{self.estudiante.nombre_completo} - {self.materia.nombre}"
    
    class Meta:
        unique_together = ['estudiante', 'materia']
        verbose_name = 'Nota'
        verbose_name_plural = 'Notas'

class ActividadCalendario(models.Model):
    TIPOS = (
        ('inscripcion', 'Inscripción'),
        ('examen', 'Examen'),
        ('festivo', 'Día Festivo'),
        ('reunion', 'Reunión'),
        ('evento', 'Evento Especial'),
    )
    
    titulo = models.CharField(max_length=200)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    fecha = models.DateField()
    descripcion = models.TextField(blank=True)
    paralelo = models.ForeignKey(Paralelo, on_delete=models.SET_NULL, null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.titulo} - {self.fecha}"
    
    class Meta:
        ordering = ['fecha']
        verbose_name = 'Actividad'
        verbose_name_plural = 'Actividades'