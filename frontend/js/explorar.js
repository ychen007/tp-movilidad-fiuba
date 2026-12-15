const usuario = obtenerUsuarioActual();
const FIUBA_PC = [-34.6176, -58.3683];
const mapa = L.map("mapa").setView(FIUBA_PC, 12);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "© OpenStreetMap"
}).addTo(mapa);

L.marker(FIUBA_PC).addTo(mapa).bindPopup("<b>FIUBA - Paseo Colón 850</b>").openPopup();

let capaRuta = null;
let viajeSeleccionado = null;
let viajesCargados = [];

function mostrarRutaPorId(id) {
    const viaje = viajesCargados.find(v => v.id === id);
    if (!viaje) return;

    if (capaRuta) mapa.removeLayer(capaRuta);
    const origen = [viaje.origen_lat, viaje.origen_lng];
    const marker = L.marker(origen).bindPopup(`Salida: ${viaje.origen_descripcion}`);
    const linea = L.polyline([origen, FIUBA_PC], { color: "#004b8d", weight: 5 });
    capaRuta = L.layerGroup([marker, linea]).addTo(mapa);
    mapa.fitBounds(linea.getBounds(), { padding: [30, 30] });
}

function abrirSolicitudPorId(id) {
    const viaje = viajesCargados.find(v => v.id === id);
    if (!viaje) return;

    viajeSeleccionado = viaje;
    document.getElementById("sol-viaje-id").textContent = viaje.id;
    document.getElementById("panel-solicitud").style.display = "block";
    mostrarRutaPorId(id);
}

function cancelarPanel() {
    document.getElementById("panel-solicitud").style.display = "none";
}

async function cargarViajes() {
    const res = await fetch(`${API_URL}/viajes`);
    viajesCargados = await res.json();
    const contenedor = document.getElementById("lista-viajes");
    contenedor.innerHTML = "";

    if (!viajesCargados.length) {
        contenedor.innerHTML = "<div class='card'><p>No hay viajes disponibles por el momento.</p></div>";
        return;
    }

    viajesCargados.forEach(v => {
        const esPropio = v.conductor_id === usuario.id;
        let botonAccion = "";

        if (esPropio) {
            botonAccion = `<small style="margin-left:8px; color:#555;"><em>(Tu viaje publicado)</em></small>`;
        } else if (v.asientos_disponibles > 0) {
            botonAccion = `<button class="btn-success" onclick="abrirSolicitudPorId(${v.id})">Pedir Lugar</button>`;
        } else {
            botonAccion = `<button disabled>Sin asientos</button>`;
        }

        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `
            <h3>${v.origen_descripcion} ➔ FIUBA</h3>
            <p><strong>Conductor:</strong> ${v.conductor_nombre} | <strong>Auto:</strong> ${v.vehiculo_texto}</p>
            <p><strong>Llegada:</strong> ${new Date(v.fecha_hora_llegada).toLocaleString()} | <strong>Precio:</strong> $${v.precio_por_pasajero}</p>
            <p><strong>Asientos libres:</strong> ${v.asientos_disponibles}</p>
            <button onclick="mostrarRutaPorId(${v.id})">Ver en Mapa</button>
            ${botonAccion}
        `;
        contenedor.appendChild(card);
    });
}

document.getElementById("form-solicitud").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
        viaje_id: viajeSeleccionado.id,
        pasajero_id: usuario.id,
        punto_encuentro_desc: document.getElementById("sol-punto").value,
        punto_lat: viajeSeleccionado.origen_lat,
        punto_lng: viajeSeleccionado.origen_lng,
        mensaje_pasajero: document.getElementById("sol-mensaje").value
    };

    const res = await fetch(`${API_URL}/solicitudes`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });
    if (res.ok) {
        alert("¡Solicitud enviada al conductor!");
        e.target.reset();
        cancelarPanel();
        cargarViajes();
    } else {
        alert("Error al enviar solicitud");
    }
});

cargarViajes();