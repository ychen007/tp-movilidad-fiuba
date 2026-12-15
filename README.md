## Descripción del Sistema

Movilidad Universitaria FIUBA es una plataforma web de viajes compartidos diseñada exclusivamente para la comunidad estudiantil de la Facultad de Ingeniería de la Universidad de Buenos Aires. Su objetivo es conectar a estudiantes  para coordinar traslados hacia y desde la facu, optimizando costos de viaje y facilitando la movilidad diaria.

## Funciones

Acceso Institucional Validado: Registro e inicio de sesión restringidos únicamente a correos electrónicos con dominio @fi.uba.ar
Gestión de Perfil y Roles: Cada estudiante puede configurar su perfil personal y operar con rol de Pasajero o Conductor, además de editar sus datos o dar de baja su cuenta.
Registro de Vehículos: Los conductores pueden dar de alta, editar y eliminar sus automóviles (patente, marca, modelo, color, año y capacidad de pasajeros).
Publicación y Búsqueda de Viajes:Los conductores indican su punto exacto de salida, horario de llegada a FIUBA, asientos disponibles y contribución por pasajero, mientras que los pasajeros exploran los viajes activos y envían solicitudes indicando su punto de encuentro.

## Arquitectura 
El sistema sigue una arquitectura :
Frontend: HTML, CSS, JavaScript 
Backend: API REST desarrollada en Python
Base de Datos: PostgreSQL con persistencia de datos mediante volúmenes de Docker

## Instrucciones para Configurarlo y Levantarlo
# Prerrequisitos
.Tener instalado Docker y Docker Compose (o Docker Desktop en Windows / macOS).
.Tener libres los puertos 5000 (Backend), 8080 (Frontend) y 5432 (PostgreSQL).

# Pasos para Levantarlo
Clonar el repositorio y entrar a la carpeta del proyecto:

.git clone <URL_DEL_REPOSITORIO>
.cd tp-movilidad-fiuba

Construir las imágenes y levantar los contenedores en segundo plano:
.docker-compose up -d --build

##  Capturas de Pantalla del Funcionamiento
![alt text](![image-2.png](https://github.com/ychen007/tp-movilidad-fiuba/blob/cbd80d756be055410aad65242661ecd932d949bf/image.png))