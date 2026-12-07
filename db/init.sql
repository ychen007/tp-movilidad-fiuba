CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL CHECK (email LIKE '%@fi.uba.ar'),
    password_hash VARCHAR(255) NOT NULL,
    telefono VARCHAR(30) NOT NULL,
    padron VARCHAR(20) UNIQUE NOT NULL,
    rol_preferido VARCHAR(20) DEFAULT 'pasajero'
);

CREATE TABLE vehiculos (
    id SERIAL PRIMARY KEY,
    conductor_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    patente VARCHAR(15) UNIQUE NOT NULL,
    marca VARCHAR(50) NOT NULL,
    modelo VARCHAR(50) NOT NULL,
    color VARCHAR(30) NOT NULL,
    anio INTEGER NOT NULL,
    capacidad_pasajeros INTEGER NOT NULL
);

CREATE TABLE viajes (
    id SERIAL PRIMARY KEY,
    conductor_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    vehiculo_id INTEGER NOT NULL REFERENCES vehiculos(id) ON DELETE CASCADE,
    origen_descripcion VARCHAR(200) NOT NULL,
    origen_lat DECIMAL(10, 7) NOT NULL,
    origen_lng DECIMAL(10, 7) NOT NULL,
    destino_sede VARCHAR(100) DEFAULT 'FIUBA - Paseo Colón 850',
    fecha_hora_llegada TIMESTAMP NOT NULL,
    asientos_disponibles INTEGER NOT NULL CHECK (asientos_disponibles >= 0),
    precio_por_pasajero DECIMAL(10, 2) NOT NULL,
    estado VARCHAR(20) DEFAULT 'activo'
);

CREATE TABLE solicitudes (
    id SERIAL PRIMARY KEY,
    viaje_id INTEGER NOT NULL REFERENCES viajes(id) ON DELETE CASCADE,
    pasajero_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    punto_encuentro_desc VARCHAR(200) NOT NULL,
    punto_lat DECIMAL(10, 7) NOT NULL,
    punto_lng DECIMAL(10, 7) NOT NULL,
    mensaje_pasajero VARCHAR(255),
    estado VARCHAR(20) DEFAULT 'pendiente',
    fecha_creacion TIMESTAMP DEFAULT now()
);

