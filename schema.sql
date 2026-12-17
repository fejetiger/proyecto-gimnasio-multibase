-- Esquema relacional para el Sistema de Gestión de Gimnasio (MySQL)

CREATE DATABASE IF NOT EXISTS gimnasio_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE gimnasio_db;

CREATE TABLE IF NOT EXISTS socios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    correo VARCHAR(120) NOT NULL UNIQUE,
    telefono VARCHAR(20),
    estado ENUM('activo', 'inactivo') NOT NULL DEFAULT 'activo',
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS membresias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE,
    duracion_dias INT NOT NULL,
    precio DECIMAL(10, 2) NOT NULL,
    descripcion VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS entrenadores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    especialidad VARCHAR(100) NOT NULL,
    correo VARCHAR(120) NOT NULL UNIQUE,
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS pagos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    socio_id INT NOT NULL,
    membresia_id INT NOT NULL,
    monto DECIMAL(10, 2) NOT NULL,
    metodo_pago ENUM('efectivo', 'tarjeta', 'transferencia') NOT NULL,
    fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_vencimiento DATE NOT NULL,
    CONSTRAINT fk_pagos_socio FOREIGN KEY (socio_id) REFERENCES socios(id) ON DELETE CASCADE,
    CONSTRAINT fk_pagos_membresia FOREIGN KEY (membresia_id) REFERENCES membresias(id) ON DELETE RESTRICT
);

-- Datos iniciales de ejemplo
INSERT INTO membresias (nombre, duracion_dias, precio, descripcion) VALUES
('Mensual Básico', 30, 550.00, 'Acceso general a área de pesas y cardio'),
('Trimestral Plus', 90, 1450.00, 'Acceso general + clases grupales'),
('Anual VIP', 365, 5200.00, 'Acceso total + asesoría personalizada');

INSERT INTO entrenadores (nombre, especialidad, correo, activo) VALUES
('Carlos Mendoza', 'Fuerza e Hipertrofia', 'carlos.mendoza@gimnasio.local', TRUE),
('Lucía Herrera', 'Cardio y Funcional', 'lucia.herrera@gimnasio.local', TRUE);

INSERT INTO socios (nombre, correo, telefono, estado) VALUES
('Ana Torres', 'ana.torres@correo.local', '555-0101', 'activo'),
('Luis Ramírez', 'luis.ramirez@correo.local', '555-0102', 'activo');
