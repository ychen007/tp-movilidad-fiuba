const API_URL = "http://localhost:5000/api";

function obtenerUsuarioActual() {
    const data = localStorage.getItem("usuario_fiuba");
    if (!data) {
        window.location.href = "index.html";
        return null;
    }
    return JSON.parse(data);
}

function cerrarSesion() {
    localStorage.removeItem("usuario_fiuba");
    window.location.href = "index.html";
}
