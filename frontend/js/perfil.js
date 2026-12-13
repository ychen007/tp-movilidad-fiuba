const usuario = obtenerUsuarioActual();
document.getElementById("perf-nombre").value = usuario.nombre;
document.getElementById("perf-apellido").value = usuario.apellido;
document.getElementById("perf-telefono").value = usuario.telefono;
document.getElementById("perf-rol").value = usuario.rol_preferido;

document.getElementById("form-perfil").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
        nombre: document.getElementById("perf-nombre").value,
        apellido: document.getElementById("perf-apellido").value,
        telefono: document.getElementById("perf-telefono").value,
        rol_preferido: document.getElementById("perf-rol").value
    };
    const res = await fetch(`${API_URL}/usuarios/${usuario.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });
    if (res.ok) {
        const actualizado = await res.json();
        localStorage.setItem("usuario_fiuba", JSON.stringify(actualizado));
        alert("Perfil actualizado");
    }
});

async function eliminarCuenta() {
    if (!confirm("¿Seguro que querés eliminar tu cuenta definitivamente?")) return;
    await fetch(`${API_URL}/usuarios/${usuario.id}`, { method: "DELETE" });
    cerrarSesion();
}

document.getElementById("form-vehiculo").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
        conductor_id: usuario.id,
        patente: document.getElementById("veh-patente").value,
        marca: document.getElementById("veh-marca").value,
        modelo: document.getElementById("veh-modelo").value,
        color: document.getElementById("veh-color").value,
        anio: parseInt(document.getElementById("veh-anio").value),
        capacidad_pasajeros: parseInt(document.getElementById("veh-capacidad").value)
    };
    const res = await fetch(`${API_URL}/vehiculos`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });
    if (res.ok) {
        e.target.reset();
        cargarVehiculos();
    } else {
        alert("Error al agregar vehículo");
    }
});

async function cargarVehiculos() {
    const res = await fetch(`${API_URL}/vehiculos?conductor_id=${usuario.id}`);
    const autos = await res.json();
    document.getElementById("lista-vehiculos").innerHTML = autos.map(a => `
        <div style="border-bottom:1px solid #eee; padding:8px 0;">
            <strong>${a.marca} ${a.modelo}</strong> (${a.color}, ${a.anio}) - Patente: <b>${a.patente}</b>
            <button onclick="editarVehiculo(${a.id}, '${a.patente}', '${a.marca}', '${a.modelo}', '${a.color}', ${a.anio}, ${a.capacidad_pasajeros})">Editar</button>
            <button class="btn-danger" onclick="eliminarVehiculo(${a.id})">Borrar</button>
        </div>
    `).join("");
}

async function editarVehiculo(id, patente, marca, modelo, color, anio, cap) {
    const nuevoColor = prompt("Nuevo color:", color);
    if (!nuevoColor) return;
    await fetch(`${API_URL}/vehiculos/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ patente, marca, modelo, color: nuevoColor, anio, capacidad_pasajeros: cap })
    });
    cargarVehiculos();
}

async function eliminarVehiculo(id) {
    if (!confirm("¿Eliminar vehículo?")) return;
    await fetch(`${API_URL}/vehiculos/${id}`, { method: "DELETE" });
    cargarVehiculos();
}

async function cargarMisSolicitudes() {
    const res = await fetch(`${API_URL}/solicitudes?pasajero_id=${usuario.id}`);
    const sols = await res.json();
    document.getElementById("mis-solicitudes-pasajero").innerHTML = sols.length ? sols.map(s => `
        <div style="border-bottom:1px solid #eee; padding:8px 0;">
            Viaje desde <strong>${s.viaje_origen}</strong> | Punto encuentro: ${s.punto_encuentro_desc}
            <span class="badge badge-${s.estado}">${s.estado}</span>
            <button onclick="editarSolicitud(${s.id}, '${s.punto_encuentro_desc}', '${s.mensaje_pasajero || ""}')">Editar punto</button>
            <button class="btn-danger" onclick="cancelarSolicitud(${s.id})">Cancelar</button>
        </div>
    `).join("") : "<p>No hiciste ninguna solicitud todavía.</p>";
}

async function editarSolicitud(id, punto, mensaje) {
    const nuevoPunto = prompt("Nuevo punto de encuentro:", punto);
    if (!nuevoPunto) return;
    await fetch(`${API_URL}/solicitudes/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ punto_encuentro_desc: nuevoPunto, mensaje_pasajero: mensaje })
    });
    cargarMisSolicitudes();
}

async function cancelarSolicitud(id) {
    if (!confirm("¿Cancelar solicitud?")) return;
    await fetch(`${API_URL}/solicitudes/${id}`, { method: "DELETE" });
    cargarMisSolicitudes();
}

cargarVehiculos();
cargarMisSolicitudes();
