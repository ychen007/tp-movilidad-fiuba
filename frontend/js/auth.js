document.getElementById("form-login").addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;
    const res = await fetch(`${API_URL}/usuarios/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (res.ok) {
        localStorage.setItem("usuario_fiuba", JSON.stringify(data));
        window.location.href = "explorar.html";
    } else {
        alert(data.detail || "Error no se pudo iniciar sesión");
    }
});

document.getElementById("form-registro").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
        nombre: document.getElementById("reg-nombre").value,
        apellido: document.getElementById("reg-apellido").value,
        email: document.getElementById("reg-email").value,
        password: document.getElementById("reg-password").value,
        telefono: document.getElementById("reg-telefono").value,
        padron: document.getElementById("reg-padron").value,
        rol_preferido: document.getElementById("reg-rol").value
    };
    const res = await fetch(`${API_URL}/usuarios/registro`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (res.ok) {
        localStorage.setItem("usuario_fiuba", JSON.stringify(data));
        window.location.href = "explorar.html";
    } else {
        alert(data.detail || "Error en el registro");
    }
});
