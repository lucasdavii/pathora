const isStandalone = window.location.protocol === "file:" ||
    window.location.pathname.includes("/frontend/html/");
const API_BASE = isStandalone ? "http://127.0.0.1:5000/api" : "/api";

export async function apiRequest(path, options = {}) {
    const requestOptions = Object.assign({}, options);
    requestOptions.headers = Object.assign(
        { "Content-Type": "application/json" },
        options.headers || {}
    );
    const response = await fetch(API_BASE + path, requestOptions);

    let payload;
    try {
        payload = await response.json();
    } catch (error) {
        throw new Error("O servidor respondeu em um formato inesperado.");
    }

    if (!response.ok || !payload.ok) {
        throw new Error((payload.error && payload.error.message) || "Não foi possível concluir a operação.");
    }

    return payload.data;
}
