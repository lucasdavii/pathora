import { apiRequest } from "./api.js";


const map = L.map("mapa", {
    zoomControl: true,
    attributionControl: true
}).setView([-3.7296, -40.9920], 11);

const tiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors",
    maxZoom: 19
}).addTo(map);

tiles.on("tileerror", () => {
    document.querySelector("#mapa-fonte").textContent =
        "Falha de conexão com o mapa base — nenhuma API key é necessária.";
});

let marker;


function riskColor(level) {
    if (level === "alto") return "#ef4444";
    if (level === "medio") return "#f59e0b";
    return "#38bdf8";
}


function riskName(level) {
    if (level === "alto") return "Alto";
    if (level === "medio") return "Médio";
    return "Baixo";
}


function icon(level) {
    return L.divIcon({
        className: "",
        html: `<div class="marcador-risco marcador-${level}" style="--cor-risco: ${riskColor(level)}"><span></span></div>`,
        iconSize: [34, 34],
        iconAnchor: [17, 17],
        popupAnchor: [0, -18]
    });
}


function popup(panel) {
    const weather = panel.weather;
    const risk = panel.risk;
    return `
        <div class="popup-risco popup-${risk.level}">
            <div class="popup-header">
                <div><span class="popup-label">${riskName(risk.level)} nível de atenção</span><h3>${weather.city}</h3></div>
                <strong class="popup-doenca">Dengue</strong>
            </div>
            <div class="popup-grid">
                <div><span>Temperatura</span><strong>${weather.temperature.toFixed(1)}°C</strong></div>
                <div><span>Umidade</span><strong>${weather.humidity.toFixed(0)}%</strong></div>
                <div><span>Precipitação</span><strong>${weather.rainfall_mm.toFixed(1)} mm</strong></div>
            </div>
            <div class="popup-bloco"><span>Leitura</span><p>${risk.summary}</p></div>
            <div class="popup-bloco"><span>Ação sugerida</span><p>${risk.actions[0]}</p></div>
            <div class="popup-footer"><span>Fonte</span><strong>${weather.source}</strong></div>
        </div>`;
}


function render(panel) {
    const weather = panel.weather;
    const risk = panel.risk;
    if (marker) marker.remove();
    marker = L.marker([weather.latitude, weather.longitude], {
        icon: icon(risk.level)
    }).addTo(map).bindPopup(popup(panel), {
        className: "popup-arc",
        maxWidth: 340
    }).openPopup();

    document.querySelector("#mapa-nivel").textContent = `${riskName(risk.level)} · ${risk.score}/${risk.max_score}`;
    document.querySelector("#mapa-leitura").textContent = weather.observed_at;
    document.querySelector("#mapa-fonte").textContent = weather.demo_mode
        ? "Dados de contingência"
        : weather.source;
}


async function loadMap() {
    try {
        render(await apiRequest("/dashboard"));
    } catch (error) {
        document.querySelector("#mapa-fonte").textContent = error.message;
    }
}

loadMap();
