// Función para crear gráfico de pastel
function crearGraficoPastel(datos) {
    const canvas = document.getElementById('graficoEstadisticas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    
    // Destruir gráfico existente si hay
    if (window.miGrafico) {
        window.miGrafico.destroy();
    }
    
    window.miGrafico = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Excelente (4.5-5.0)', 'Bueno (3.5-4.4)', 'Regular (2.5-3.4)', 'Bajo (0-2.4)'],
            datasets: [{
                data: datos,
                backgroundColor: ['#28a745', '#ffc107', '#ff6b35', '#dc3545'],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { font: { size: 12 } }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.raw || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} estudiantes (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Función para cargar estadísticas
function cargarEstadisticas() {
    fetch('/api/estadisticas-completas/')
        .then(response => response.json())
        .then(data => {
            if (data.error) return;
            
            if (document.getElementById('graficoEstadisticas')) {
                crearGraficoPastel([
                    data.excelente || 0,
                    data.bueno || 0,
                    data.regular || 0,
                    data.bajo || 0
                ]);
            }
            
            // Actualizar tarjetas
            if (document.getElementById('totalEstudiantes')) {
                document.getElementById('totalEstudiantes').innerText = data.total || 0;
            }
            if (document.getElementById('promedioGeneral')) {
                document.getElementById('promedioGeneral').innerText = (data.promedio || 0).toFixed(2);
            }
            if (document.getElementById('tasaAprobacion')) {
                document.getElementById('tasaAprobacion').innerText = ((data.tasaAprobacion || 0) * 100).toFixed(1) + '%';
            }
            
            // Actualizar tabla de materias
            const tbody = document.getElementById('tablaMaterias');
            if (tbody && data.materias) {
                tbody.innerHTML = '';
                data.materias.forEach(materia => {
                    const row = tbody.insertRow();
                    row.innerHTML = `
                        <td>${materia.nombre}</td>
                        <td><strong>${materia.promedio.toFixed(2)}</strong></td>
                        <td style="color: #28a745;">${materia.mejor_nota.toFixed(2)}</td>
                        <td style="color: #dc3545;">${materia.peor_nota.toFixed(2)}</td>
                        <td>${materia.aprobados}/${materia.total_estudiantes} (${((materia.aprobados/materia.total_estudiantes)*100).toFixed(1)}%)</td>
                    `;
                });
            }
        })
        .catch(error => console.error('Error:', error));
}

// Animación de números al hacer scroll
const observerOptions = { threshold: 0.1, rootMargin: '0px 0px -50px 0px' };
const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Ejecutar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', function() {
    // Animar tarjetas
    document.querySelectorAll('.card, .stat-card').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'all 0.6s ease';
        observer.observe(el);
    });
    
    // Cargar estadísticas si estamos en la página de estadísticas
    if (document.getElementById('graficoEstadisticas')) {
        cargarEstadisticas();
    }
});