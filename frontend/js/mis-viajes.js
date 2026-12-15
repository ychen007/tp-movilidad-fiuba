const usuario = obtenerUsuarioActual();
const mapaCrear = L.map("mapa-crear").setView([-34.6037, -58.3816], 11);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png").addTo(mapaCrear);

let marcadorSalida = L.marker([-34.6180, -58.4360]).addTo(mapaCrear);
let viajesConductor = [];

mapaCrear.on("click", (e) => {
    marcadorSalida.setLatLng(e.latlng);
    document.getElementById("viaje-lat").value = e.latlng.lat.toFixed(6);
    document.getElementById("viaje-lng").value = e.latlng.lng.toFixed(6);
});

async function cargarVehiculosSelect() {
    const res = await fetch(`${API_URL}/vehiculos?conductor_id=${usuario.id}`);
    const vehiculos = await res.json();
    const select = document.getElementById("viaje-vehiculo");
    select.innerHTML = vehiculos.length
        ? vehiculos.map(v => `<option value="${v.id}">${v.marca} ${v.modelo} (${v.patente})</option>`).join("")
        : `<option value="">No tenés autos cargados (andá a Mi Perfil)</option>`;
}

document.getElementById("form-crear-viaje").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
        conductor_id: usuario.id,
        vehiculo_id: parseInt(document.getElementById("viaje-vehiculo").value),
        origen_descripcion: document.getElementById("viaje-origen").value,
        origen_lat: parseFloat(document.getElementById("viaje-lat").value),
        origen_lng: parseFloat(document.getElementById("viaje-lng").value),
        fecha_hora_llegada: document.getElementById("viaje-fecha").value,
        asientos_disponibles: parseInt(document.getElementById("viaje-asientos").value),
        precio_por_pasajero: parseFloat(document.getElementById("viaje-precio").value)
    };
    const res = await fetch(`${API_URL}/viajes`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });
    if (res.ok) {
        alert("Viaje publicado correctamente");
        cargarMisViajes();
    } else {
        alert("Error al publicar viaje (verificá tener un auto cargado)");
    }
});

async function cargarMisViajes() {
    const res = await fetch(`${API_URL}/viajes?conductor_id=${usuario.id}`);
    viajesConductor = await res.json();
    const cont = document.getElementById("mis-viajes-lista");
    cont.innerHTML = "";

    for (const v of viajesConductor) {
        const resSol = await fetch(`${API_URL}/solicitudes?viaje_id=${v.id}`);
        const solicitudes = await resSol.json();
        const hayCupo = v.asientos_disponibles > 0;

        const htmlSolicitudes = solicitudes.map(s => `
            <div style="border-top:1px solid #eee; padding-top:8px; margin-top:8px;">
                <strong>${s.pasajero_nombre}</strong> (${s.pasajero_telefono}) - Punto: ${s.punto_encuentro_desc}
                <span class="badge badge-${s.estado}">${s.estado}</span><br>
                <small>"${s.mensaje_pasajero || ""}"</small><br>
                ${s.estado === "pendiente" ? `
                    <button class="btn-success" ${!hayCupo ? "disabled title='No quedan asientos libres'" : ""} onclick="responderSolicitud(${s.id}, 'aceptada')">Aceptar</button>
                    <button class="btn-danger" onclick="responderSolicitud(${s.id}, 'rechazada')">Rechazar</button>
                ` : ""}
            </div>
        `).join("");

        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `
            <h3>${v.origen_descripcion}</h3>
            <p>Llegada: ${new Date(v.fecha_hora_llegada).toLocaleString()} | Asientos: ${v.asientos_disponibles} | $${v.precio_por_pasajero}</p>
            <button onclick="editarViaje(${v.id})">Editar</button>
            <button class="btn-danger" onclick="eliminarViaje(${v.id})">Eliminar Viaje</button>
            <h4>Solicitudes recibidas:</h4>
            ${htmlSolicitudes || "<p><small>Sin solicitudes aún.</small></p>"}
        `;
        cont.appendChild(card);
    }
}

async function responderSolicitud(id, estado) {
    await fetch(`${API_URL}/solicitudes/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ estado })
    });
    cargarMisViajes();
}

async function editarViaje(id) {
    const v = viajesConductor.find(item => item.id === id);
    if (!v) return;

    const nuevoPrecio = prompt("Nuevo precio por pasajero:", v.precio_por_pasajero);
    const nuevosAsientos = prompt("Nuevos asientos disponibles:", v.asientos_disponibles);
    if (nuevoPrecio === null || nuevosAsientos === null) return;

    await fetch(`${API_URL}/viajes/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            origen_descripcion: v.origen_descripcion,
            fecha_hora_llegada: v.fecha_hora_llegada,
            asientos_disponibles: parseInt(nuevosAsientos),
            precio_por_pasajero: parseFloat(nuevoPrecio)
        })
    });
    cargarMisViajes();
}

async function eliminarViaje(id) {
    if (!confirm("¿Eliminar este viaje?")) return;
    await fetch(`${API_URL}/viajes/${id}`, { method: "DELETE" });
    cargarMisViajes();
}

cargarVehiculosSelect();
cargarMisViajes();