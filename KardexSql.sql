
-- =====================================================
-- 1. TABLA DE USUARIOS
-- =====================================================
CREATE TABLE Usuarios (
    id INT IDENTITY(1,1) PRIMARY KEY,
    username VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(128) NOT NULL,
    email VARCHAR(254) NOT NULL,
    first_name VARCHAR(150) NOT NULL,
    last_name VARCHAR(150) NOT NULL,
    rol VARCHAR(20) NOT NULL CHECK (rol IN ('director', 'docente', 'estudiante', 'tutor')),
    telefono VARCHAR(15) NULL,
    direccion TEXT NULL,
    fecha_nacimiento DATE NULL,
    is_active BIT NOT NULL DEFAULT 1,
    is_staff BIT NOT NULL DEFAULT 0,
    is_superuser BIT NOT NULL DEFAULT 0,
    date_joined DATETIME NOT NULL DEFAULT GETDATE(),
    last_login DATETIME NULL
);
GO

-- =====================================================
-- 2. TABLA DE PARALELOS (AULAS)
-- =====================================================
CREATE TABLE Paralelos (
    id INT IDENTITY(1,1) PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('primaria', 'secundaria')),
    nivel INT NOT NULL,
    orden INT NOT NULL DEFAULT 0
);
GO

-- =====================================================
-- 3. TABLA DE ESTUDIANTES
-- =====================================================
CREATE TABLE Estudiantes (
    id INT IDENTITY(1,1) PRIMARY KEY,
    usuario_id INT NOT NULL,
    carnet_identidad VARCHAR(8) NOT NULL UNIQUE,
    nombre_completo VARCHAR(200) NOT NULL,
    nombre_tutor VARCHAR(200) NULL,
    telefono_tutor VARCHAR(20) NULL,
    paralelo_id INT NULL,
    fecha_registro DATETIME NOT NULL DEFAULT GETDATE(),
    fecha_actualizacion DATETIME NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (usuario_id) REFERENCES Usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (paralelo_id) REFERENCES Paralelos(id) ON DELETE SET NULL
);
GO

-- =====================================================
-- 4. TABLA DE MATERIAS
-- =====================================================
CREATE TABLE Materias (
    id INT IDENTITY(1,1) PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    descripcion TEXT NULL,
    docente_id INT NULL,
    paralelo_id INT NULL,
    FOREIGN KEY (docente_id) REFERENCES Usuarios(id) ON DELETE SET NULL,
    FOREIGN KEY (paralelo_id) REFERENCES Paralelos(id) ON DELETE SET NULL
);
GO

-- =====================================================
-- 5. TABLA DE NOTAS
-- =====================================================
CREATE TABLE Notas (
    id INT IDENTITY(1,1) PRIMARY KEY,
    estudiante_id INT NOT NULL,
    materia_id INT NOT NULL,
    docente_id INT NULL,
    nota_parcial1 DECIMAL(4,2) NOT NULL DEFAULT 0,
    nota_parcial2 DECIMAL(4,2) NOT NULL DEFAULT 0,
    nota_parcial3 DECIMAL(4,2) NOT NULL DEFAULT 0,
    nota_final DECIMAL(4,2) NOT NULL DEFAULT 0,
    observacion TEXT NULL,
    fecha_registro DATETIME NOT NULL DEFAULT GETDATE(),
    fecha_actualizacion DATETIME NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (estudiante_id) REFERENCES Estudiantes(id) ON DELETE CASCADE,
    FOREIGN KEY (materia_id) REFERENCES Materias(id) ON DELETE NO ACTION,
    FOREIGN KEY (docente_id) REFERENCES Usuarios(id) ON DELETE NO ACTION,
    CONSTRAINT UQ_Estudiante_Materia UNIQUE (estudiante_id, materia_id)
);
GO

-- =====================================================
-- 6. TABLA DE ACTIVIDADES DEL CALENDARIO
-- =====================================================
CREATE TABLE ActividadesCalendario (
    id INT IDENTITY(1,1) PRIMARY KEY,
    titulo VARCHAR(200) NOT NULL,
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('inscripcion', 'examen', 'festivo', 'reunion', 'evento')),
    fecha DATE NOT NULL,
    descripcion TEXT NULL,
    paralelo_id INT NULL,
    fecha_creacion DATETIME NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (paralelo_id) REFERENCES Paralelos(id) ON DELETE SET NULL
);
GO

-- =====================================================
-- 7. TABLA DE ASISTENCIA
-- =====================================================
CREATE TABLE Asistencia (
    id INT IDENTITY(1,1) PRIMARY KEY,
    estudiante_id INT NOT NULL,
    materia_id INT NOT NULL,
    fecha DATE NOT NULL,
    presente BIT NOT NULL DEFAULT 1,
    FOREIGN KEY (estudiante_id) REFERENCES Estudiantes(id) ON DELETE CASCADE,
    FOREIGN KEY (materia_id) REFERENCES Materias(id) ON DELETE NO ACTION
);
GO

-- =====================================================
-- 8. TABLA DE TUTORES
-- =====================================================
CREATE TABLE Tutores (
    id INT IDENTITY(1,1) PRIMARY KEY,
    usuario_id INT NOT NULL UNIQUE,
    profesion VARCHAR(100) NULL,
    direccion VARCHAR(200) NULL,
    telefono_emergencia VARCHAR(20) NULL,
    email_alternativo VARCHAR(100) NULL,
    parentesco VARCHAR(50) NULL,
    activo BIT NOT NULL DEFAULT 1,
    fecha_registro DATETIME NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (usuario_id) REFERENCES Usuarios(id) ON DELETE CASCADE
);
GO

-- =====================================================
-- 9. TABLA DE RELACIÓN ESTUDIANTE-TUTOR (CORREGIDA)
-- =====================================================
CREATE TABLE EstudianteTutor (
    id INT IDENTITY(1,1) PRIMARY KEY,
    estudiante_id INT NOT NULL,
    tutor_id INT NOT NULL,
    es_principal BIT NOT NULL DEFAULT 0,
    autorizado_recoger BIT NOT NULL DEFAULT 1,
    autorizado_notas BIT NOT NULL DEFAULT 1,
    fecha_asignacion DATETIME NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (estudiante_id) REFERENCES Estudiantes(id) ON DELETE NO ACTION,
    FOREIGN KEY (tutor_id) REFERENCES Tutores(id) ON DELETE NO ACTION,
    CONSTRAINT UQ_Estudiante_Tutor UNIQUE (estudiante_id, tutor_id)
);
GO

-- =====================================================
-- 10. TABLA DE INCIDENCIAS (CORREGIDA)
-- =====================================================
CREATE TABLE Incidencias (
    id INT IDENTITY(1,1) PRIMARY KEY,
    estudiante_id INT NOT NULL,
    tutor_id INT NULL,
    tipo VARCHAR(30) NOT NULL CHECK (tipo IN (
        'disciplinaria', 'academica', 'salud', 'asistencia', 
        'comportamiento', 'justificacion', 'reunion'
    )),
    titulo VARCHAR(200) NOT NULL,
    descripcion TEXT NOT NULL,
    fecha_incidencia DATE NOT NULL DEFAULT GETDATE(),
    gravedad VARCHAR(20) NOT NULL CHECK (gravedad IN ('leve', 'moderada', 'grave', 'urgente')),
    estado VARCHAR(20) NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'en_proceso', 'resuelta', 'cerrada')),
    registrado_por INT NOT NULL,
    fecha_resolucion DATE NULL,
    resolucion TEXT NULL,
    fecha_registro DATETIME NOT NULL DEFAULT GETDATE(),
    fecha_actualizacion DATETIME NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (estudiante_id) REFERENCES Estudiantes(id) ON DELETE NO ACTION,
    FOREIGN KEY (tutor_id) REFERENCES Tutores(id) ON DELETE SET NULL,
    FOREIGN KEY (registrado_por) REFERENCES Usuarios(id) ON DELETE NO ACTION
);
GO

-- =====================================================
-- 11. TABLA DE SEGUIMIENTO DE INCIDENCIAS
-- =====================================================
CREATE TABLE IncidenciaSeguimiento (
    id INT IDENTITY(1,1) PRIMARY KEY,
    incidencia_id INT NOT NULL,
    usuario_id INT NOT NULL,
    comentario TEXT NOT NULL,
    fecha_comentario DATETIME NOT NULL DEFAULT GETDATE(),
    archivo_adjunto VARCHAR(500) NULL,
    FOREIGN KEY (incidencia_id) REFERENCES Incidencias(id) ON DELETE NO ACTION,
    FOREIGN KEY (usuario_id) REFERENCES Usuarios(id) ON DELETE NO ACTION
);
GO

-- =====================================================
-- ÍNDICES
-- =====================================================
CREATE INDEX IX_Usuarios_Rol ON Usuarios(rol);
CREATE INDEX IX_Usuarios_Username ON Usuarios(username);
CREATE INDEX IX_Estudiantes_Paralelo ON Estudiantes(paralelo_id);
CREATE INDEX IX_Estudiantes_Carnet ON Estudiantes(carnet_identidad);
CREATE INDEX IX_Materias_Docente ON Materias(docente_id);
CREATE INDEX IX_Materias_Paralelo ON Materias(paralelo_id);
CREATE INDEX IX_Notas_Estudiante ON Notas(estudiante_id);
CREATE INDEX IX_Notas_Materia ON Notas(materia_id);
CREATE INDEX IX_Actividades_Fecha ON ActividadesCalendario(fecha);
CREATE INDEX IX_Incidencias_Estudiante ON Incidencias(estudiante_id);
CREATE INDEX IX_Incidencias_Fecha ON Incidencias(fecha_incidencia);
CREATE INDEX IX_Incidencias_Estado ON Incidencias(estado);
CREATE INDEX IX_Tutores_Usuario ON Tutores(usuario_id);
CREATE INDEX IX_EstudianteTutor_Estudiante ON EstudianteTutor(estudiante_id);
CREATE INDEX IX_EstudianteTutor_Tutor ON EstudianteTutor(tutor_id);
GO

-- =====================================================
-- INSERTAR DATOS DE PRUEBA
-- =====================================================

-- 1. Director
INSERT INTO Usuarios (username, password, email, first_name, last_name, rol, is_active, is_staff, is_superuser)
VALUES ('director', 'pbkdf2_sha256$600000$abc123', 'director@colegio.com', 'Administrador', 'Sistema', 'director', 1, 1, 1);
GO

-- 2. Paralelos
INSERT INTO Paralelos (nombre, tipo, nivel, orden) VALUES
('Primero Primaria', 'primaria', 1, 1),
('Segundo Primaria', 'primaria', 2, 2),
('Tercero Primaria', 'primaria', 3, 3),
('Cuarto Primaria', 'primaria', 4, 4),
('Quinto Primaria', 'primaria', 5, 5),
('Sexto Primaria', 'primaria', 6, 6),
('Primero Secundaria', 'secundaria', 1, 7),
('Segundo Secundaria', 'secundaria', 2, 8),
('Tercero Secundaria', 'secundaria', 3, 9),
('Cuarto Secundaria', 'secundaria', 4, 10),
('Quinto Secundaria', 'secundaria', 5, 11),
('Sexto Secundaria', 'secundaria', 6, 12);
GO

-- 3. Docentes
INSERT INTO Usuarios (username, password, email, first_name, last_name, rol) VALUES
('carlos_ramirez', 'pbkdf2_sha256$600000$abc123', 'carlos@colegio.com', 'Carlos', 'Ramírez', 'docente'),
('maria_gonzalez', 'pbkdf2_sha256$600000$abc123', 'maria@colegio.com', 'María', 'González', 'docente'),
('jose_fernandez', 'pbkdf2_sha256$600000$abc123', 'jose@colegio.com', 'José', 'Fernández', 'docente'),
('ana_mercado', 'pbkdf2_sha256$600000$abc123', 'ana@colegio.com', 'Ana', 'Mercado', 'docente'),
('pedro_castillo', 'pbkdf2_sha256$600000$abc123', 'pedro@colegio.com', 'Pedro', 'Castillo', 'docente'),
('laura_vargas', 'pbkdf2_sha256$600000$abc123', 'laura@colegio.com', 'Laura', 'Vargas', 'docente'),
('roberto_mamani', 'pbkdf2_sha256$600000$abc123', 'roberto@colegio.com', 'Roberto', 'Mamani', 'docente'),
('patricia_lima', 'pbkdf2_sha256$600000$abc123', 'patricia@colegio.com', 'Patricia', 'Lima', 'docente');
GO

-- 4. Materias
INSERT INTO Materias (nombre, codigo, descripcion) VALUES
('Matemáticas', 'MAT101', 'Álgebra, geometría y cálculo'),
('Lengua y Literatura', 'LEN101', 'Gramática, ortografía y literatura'),
('Ciencias Naturales', 'CIE101', 'Biología, química y física básica'),
('Historia', 'HIS101', 'Historia universal y de Bolivia'),
('Geografía', 'GEO101', 'Geografía física y humana'),
('Inglés', 'ING101', 'Inglés básico e intermedio'),
('Educación Física', 'EDF101', 'Deportes y actividades físicas'),
('Arte y Música', 'ART101', 'Dibujo, pintura y música');
GO

-- 5. Asignar materias a docentes
UPDATE Materias SET docente_id = 2 WHERE id = 1;
UPDATE Materias SET docente_id = 3 WHERE id = 2;
UPDATE Materias SET docente_id = 4 WHERE id = 3;
UPDATE Materias SET docente_id = 5 WHERE id = 4;
UPDATE Materias SET docente_id = 6 WHERE id = 5;
UPDATE Materias SET docente_id = 7 WHERE id = 6;
UPDATE Materias SET docente_id = 8 WHERE id = 7;
UPDATE Materias SET docente_id = 9 WHERE id = 8;
GO

-- 6. Estudiantes
INSERT INTO Usuarios (username, password, email, first_name, last_name, rol) VALUES
('12345678', 'pbkdf2_sha256$600000$abc123', 'mateo@estudiante.com', 'Mateo', 'Flores', 'estudiante'),
('87654321', 'pbkdf2_sha256$600000$abc123', 'sofia@estudiante.com', 'Sofía', 'Mendoza', 'estudiante'),
('11111111', 'pbkdf2_sha256$600000$abc123', 'lucas@estudiante.com', 'Lucas', 'Rojas', 'estudiante'),
('22222222', 'pbkdf2_sha256$600000$abc123', 'valentina@estudiante.com', 'Valentina', 'Torrez', 'estudiante'),
('33333333', 'pbkdf2_sha256$600000$abc123', 'santiago@estudiante.com', 'Santiago', 'Vargas', 'estudiante');
GO

INSERT INTO Estudiantes (usuario_id, carnet_identidad, nombre_completo, nombre_tutor, telefono_tutor, paralelo_id) VALUES
((SELECT id FROM Usuarios WHERE username = '12345678'), '12345678', 'Mateo Flores', 'Carlos Flores', '71234567', 1),
((SELECT id FROM Usuarios WHERE username = '87654321'), '87654321', 'Sofía Mendoza', 'María Mendoza', '72345678', 2),
((SELECT id FROM Usuarios WHERE username = '11111111'), '11111111', 'Lucas Rojas', 'José Rojas', '73456789', 3),
((SELECT id FROM Usuarios WHERE username = '22222222'), '22222222', 'Valentina Torrez', 'Ana Torrez', '74567890', 4),
((SELECT id FROM Usuarios WHERE username = '33333333'), '33333333', 'Santiago Vargas', 'Pedro Vargas', '75678901', 5);
GO

-- 7. Notas
INSERT INTO Notas (estudiante_id, materia_id, docente_id, nota_parcial1, nota_parcial2, nota_parcial3, nota_final) VALUES
(1, 1, 2, 4.5, 5.0, 4.8, 4.77),
(1, 2, 3, 3.5, 4.0, 3.8, 3.77),
(1, 3, 4, 5.0, 4.5, 4.9, 4.80),
(2, 1, 2, 3.0, 3.5, 3.2, 3.23),
(2, 2, 3, 4.0, 4.5, 4.2, 4.23),
(3, 1, 2, 5.5, 6.0, 5.8, 5.77),
(4, 1, 2, 4.0, 4.5, 4.2, 4.23),
(5, 2, 3, 3.5, 4.0, 3.8, 3.77);
GO

-- 8. Actividades
INSERT INTO ActividadesCalendario (titulo, tipo, fecha, descripcion) VALUES
('Inscripciones 2025', 'inscripcion', '2025-02-01', 'Periodo de inscripciones'),
('Examenes Parciales', 'examen', '2025-03-15', 'Primer parcial'),
('Día del Estudiante', 'festivo', '2025-04-11', 'Celebración'),
('Reunión de Padres', 'reunion', '2025-03-20', 'Reunión general'),
('Feria de Ciencias', 'evento', '2025-05-10', 'Exposición de proyectos');
GO

-- 9. Tutores
INSERT INTO Usuarios (username, password, email, first_name, last_name, rol, telefono) VALUES
('carlos_tutor', 'pbkdf2_sha256$600000$abc123', 'carlos.tutor@colegio.com', 'Carlos', 'Flores', 'tutor', '71234567'),
('maria_tutor', 'pbkdf2_sha256$600000$abc123', 'maria.tutor@colegio.com', 'María', 'Mendoza', 'tutor', '72345678'),
('jose_tutor', 'pbkdf2_sha256$600000$abc123', 'jose.tutor@colegio.com', 'José', 'Rojas', 'tutor', '73456789'),
('ana_tutor', 'pbkdf2_sha256$600000$abc123', 'ana.tutor@colegio.com', 'Ana', 'Torrez', 'tutor', '74567890');
GO

INSERT INTO Tutores (usuario_id, profesion, direccion, telefono_emergencia, parentesco) VALUES
((SELECT id FROM Usuarios WHERE username = 'carlos_tutor'), 'Ingeniero', 'Av. Libertador 123', '79876543', 'Padre'),
((SELECT id FROM Usuarios WHERE username = 'maria_tutor'), 'Médico', 'Calle Sucre 456', '78765432', 'Madre'),
((SELECT id FROM Usuarios WHERE username = 'jose_tutor'), 'Profesor', 'Av. América 789', '77654321', 'Padre'),
((SELECT id FROM Usuarios WHERE username = 'ana_tutor'), 'Abogada', 'Calle Bolívar 012', '76543210', 'Madre');
GO

-- 10. Relación Estudiante-Tutor
INSERT INTO EstudianteTutor (estudiante_id, tutor_id, es_principal) VALUES
(1, 1, 1),
(2, 2, 1),
(3, 3, 1),
(4, 4, 1);
GO

-- 11. Incidencias
INSERT INTO Incidencias (estudiante_id, tipo, titulo, descripcion, fecha_incidencia, gravedad, estado, registrado_por) VALUES
(1, 'disciplinaria', 'Comportamiento inapropiado', 'Interrumpió la clase repetidamente', '2026-04-01', 'leve', 'resuelta', 1),
(1, 'academica', 'Bajo rendimiento', 'No ha entregado tareas', '2026-04-05', 'moderada', 'en_proceso', 2),
(2, 'asistencia', 'Falta injustificada', 'Faltó a clases sin justificación', '2026-04-03', 'leve', 'pendiente', 3),
(3, 'salud', 'Problema médico', 'Se sintió mal durante la clase', '2026-04-07', 'urgente', 'resuelta', 4),
(2, 'comportamiento', 'Bullying', 'Reporte de acoso a compañeros', '2026-04-08', 'grave', 'en_proceso', 1);
GO

-- 12. Seguimiento de incidencias
INSERT INTO IncidenciaSeguimiento (incidencia_id, usuario_id, comentario) VALUES
(1, 1, 'Se llamó al tutor para conversar'),
(1, 2, 'El estudiante ofreció disculpas'),
(2, 2, 'Se envió comunicación al tutor'),
(3, 3, 'Pendiente de justificación'),
(4, 4, 'Se llamó a emergencias'),
(5, 1, 'Se inició investigación del caso');
GO

-- =====================================================
-- VISTAS
-- =====================================================

CREATE OR ALTER VIEW vw_IncidenciasCompletas AS
SELECT 
    i.id,
    e.nombre_completo AS Estudiante,
    e.carnet_identidad AS CI,
    i.tipo AS Tipo,
    i.titulo,
    i.descripcion,
    i.fecha_incidencia,
    i.gravedad,
    i.estado,
    u_reg.first_name + ' ' + u_reg.last_name AS RegistradoPor
FROM Incidencias i
JOIN Estudiantes e ON i.estudiante_id = e.id
JOIN Usuarios u_reg ON i.registrado_por = u_reg.id;
GO

CREATE OR ALTER VIEW vw_TutoresConEstudiantes AS
SELECT 
    u.first_name + ' ' + u.last_name AS Tutor,
    e.nombre_completo AS Estudiante,
    e.carnet_identidad AS CI_Estudiante
FROM Tutores t
JOIN Usuarios u ON t.usuario_id = u.id
JOIN EstudianteTutor et ON t.id = et.tutor_id
JOIN Estudiantes e ON et.estudiante_id = e.id;
GO

-- =====================================================
-- PROCEDIMIENTO DE REPORTE
-- =====================================================

CREATE OR ALTER PROCEDURE sp_ReporteDiarioCompleto
AS
BEGIN
    PRINT '==========================================';
    PRINT '   KARDEX ESCOLAR - DAILY REPORT';
    PRINT '   Date: ' + CAST(GETDATE() AS VARCHAR);
    PRINT '==========================================';
    
    PRINT '';
    PRINT '1. SUMMARY:';
    SELECT 
        (SELECT COUNT(*) FROM Usuarios WHERE rol = 'estudiante') AS Students,
        (SELECT COUNT(*) FROM Usuarios WHERE rol = 'docente') AS Teachers,
        (SELECT COUNT(*) FROM Usuarios WHERE rol = 'tutor') AS Tutors,
        (SELECT COUNT(*) FROM Paralelos) AS Classrooms,
        (SELECT COUNT(*) FROM Incidencias) AS Incidents;
    
    PRINT '';
    PRINT '2. INCIDENTS BY STATUS:';
    SELECT estado AS Status, COUNT(*) AS Total
    FROM Incidencias
    GROUP BY estado;
    
    PRINT '';
    PRINT '3. RECENT INCIDENTS (last 7 days):';
    SELECT 
        e.nombre_completo AS Student,
        i.titulo AS Title,
        i.gravedad AS Severity,
        i.estado AS Status
    FROM Incidencias i
    JOIN Estudiantes e ON i.estudiante_id = e.id
    WHERE i.fecha_incidencia >= DATEADD(DAY, -7, GETDATE());
    
    PRINT '==========================================';
    PRINT '   END OF REPORT';
    PRINT '==========================================';
END;
GO

-- =====================================================
-- VERIFICACIÓN FINAL
-- =====================================================
PRINT '==========================================';
PRINT 'BASE DE DATOS CREADA EXITOSAMENTE';
PRINT '==========================================';

SELECT 'Usuarios por rol' AS Consulta, rol, COUNT(*) AS Total FROM Usuarios GROUP BY rol;
SELECT 'Estudiantes' AS Consulta, nombre_completo, carnet_identidad FROM Estudiantes;
SELECT 'Docentes' AS Consulta, first_name + ' ' + last_name AS Docente FROM Usuarios WHERE rol = 'docente';
SELECT 'Tutores' AS Consulta, first_name + ' ' + last_name AS Tutor FROM Usuarios WHERE rol = 'tutor';
SELECT 'Materias' AS Consulta, nombre FROM Materias;
SELECT 'Incidencias' AS Consulta, titulo, estado FROM Incidencias;

PRINT '==========================================';
PRINT '✅ TODO COMPLETADO CORRECTAMENTE';
PRINT '==========================================';
GO