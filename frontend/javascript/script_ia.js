import { apiRequest } from "./api.js";


const ui = {
    messages: document.querySelector(".chat-msg"),
    messageInput: document.querySelector("#pergunta-cypher"),
    send: document.querySelector(".btn-enviar"),
    mode: document.querySelector("#modo-ia"),
    riskCard: document.querySelector(".risco-geral"),
    riskValue: document.querySelector(".valor-risco"),
    riskSummary: document.querySelector("#resumo-risco"),
    riskScore: document.querySelector("#pontuacao-risco"),
    temperature: document.querySelector("#temperatura-atual"),
    humidity: document.querySelector("#umidade-atual"),
    rainfall: document.querySelector("#chuva-atual"),
    source: document.querySelector("#fonte-dados"),
    observedAt: document.querySelector("#leitura-atual"),
    readingType: document.querySelector(".reading-type"),
    factors: document.querySelector("#fatores-risco"),
    actions: document.querySelector("#acoes-recomendadas"),
    refresh: document.querySelector("#atualizar-dados"),
    calculate: document.querySelector(".btn-calcular-risco"),
    presets: document.querySelectorAll(".scenario-presets button"),
    temperatureInput: document.querySelector("#temperatura"),
    humidityInput: document.querySelector("#umidade"),
    rainfallInput: document.querySelector("#precipitacao"),
    history: document.querySelector(".lista-historico"),
    alert: document.querySelector(".emitir-alerta"),
    home: document.querySelector(".btn-sair"),
    mapStatus: document.querySelector("#mapa-status")
};

const HISTORY_KEY = "arc_demo_analyses";
let currentPanel = null;
let chatHistory = [];
let miniMap = null;
let miniMarker = null;


function setStatus(message, type = "ia") {
    const paragraph = document.createElement("p");
    paragraph.textContent = message;
    paragraph.classList.add(type === "usuario" ? "msg-user" : "msg-ia");
    ui.messages.appendChild(paragraph);
    ui.messages.scrollTop = ui.messages.scrollHeight;
    return paragraph;
}


function formatDate(value) {
    if (!value) return "horário indisponível";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return value;
    return date.toLocaleString("pt-BR", {
        dateStyle: "short",
        timeStyle: "short"
    });
}


function riskColor(level) {
    if (level === "alto") return "#ef4444";
    if (level === "medio") return "#f59e0b";
    return "#38bdf8";
}


function updateMiniMap(risk, weather) {
    if (typeof L === "undefined") {
        ui.mapStatus.textContent = "Mapa indisponível; a leitura continua funcionando.";
        return;
    }

    if (!miniMap) {
        miniMap = L.map("mapa-resumo", {
            zoomControl: false,
            attributionControl: true,
            dragging: false,
            scrollWheelZoom: false,
            doubleClickZoom: false
        }).setView([weather.latitude, weather.longitude], 11);

        const tiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            attribution: "&copy; OpenStreetMap contributors",
            maxZoom: 19
        }).addTo(miniMap);
        tiles.on("tileerror", () => {
            ui.mapStatus.textContent = "Não foi possível carregar os tiles do mapa; os dados continuam disponíveis.";
        });
    }

    if (miniMarker) miniMarker.remove();
    const color = riskColor(risk.level);
    miniMarker = L.circleMarker([weather.latitude, weather.longitude], {
        radius: 12,
        color,
        fillColor: color,
        fillOpacity: 0.35,
        weight: 3
    }).addTo(miniMap).bindTooltip(
        `Tianguá · ${risk.level}`,
        { permanent: true, direction: "top" }
    );
    ui.mapStatus.textContent = `Tianguá sincronizada · nível ${risk.level}`;
}


function replaceList(container, values) {
    container.replaceChildren();
    values.forEach(value => {
        const item = document.createElement("li");
        item.textContent = value;
        container.appendChild(item);
    });
}


function renderRisk(risk) {
    ui.riskCard.classList.remove("risco-alto", "risco-medio", "risco-baixo");
    ui.riskCard.classList.add(`risco-${risk.level}`);
    ui.riskValue.textContent = risk.level === "medio" ? "MÉDIO" : risk.level.toUpperCase();
    ui.riskSummary.textContent = risk.summary;
    ui.riskScore.textContent = `${risk.score}/${risk.max_score} pontos`;
    replaceList(ui.factors, risk.factors);
    replaceList(ui.actions, risk.actions);
}


function renderWeather(weather) {
    ui.temperature.textContent = `${weather.temperature.toFixed(1)}°C`;
    ui.humidity.textContent = `${weather.humidity.toFixed(0)}%`;
    ui.rainfall.textContent = `${weather.rainfall_mm.toFixed(1)} mm`;
}


function renderPanel(panel) {
    currentPanel = panel;
    const weather = panel.weather;
    renderWeather(weather);
    ui.source.textContent = weather.demo_mode
        ? "Dados de contingência — valores de referência"
        : `Fonte: ${weather.source}`;
    ui.source.classList.toggle("fonte-demo", weather.demo_mode);
    ui.observedAt.textContent = `Leitura: ${formatDate(weather.observed_at)}`;
    ui.readingType.textContent = weather.demo_mode ? "Fallback identificado" : "Dado atual";
    renderRisk(panel.risk);
    updateMiniMap(panel.risk, weather);
}


async function loadDashboard(force = false) {
    ui.refresh.disabled = true;
    ui.source.textContent = "Atualizando dados...";
    try {
        renderPanel(await apiRequest(`/dashboard${force ? "?refresh=true" : ""}`));
    } catch (error) {
        ui.source.textContent = error.message;
        setStatus(`Cypher: ${error.message}`);
    } finally {
        ui.refresh.disabled = false;
    }
}


function readHistory() {
    try {
        return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
    } catch (error) {
        return [];
    }
}


function renderHistory() {
    const analyses = readHistory();
    ui.history.replaceChildren();
    if (!analyses.length) {
        const empty = document.createElement("p");
        empty.className = "historico-vazio";
        empty.textContent = "Nenhuma simulação salva neste navegador.";
        ui.history.appendChild(empty);
        return;
    }

    analyses.forEach(analysis => {
        const card = document.createElement("div");
        card.className = "card-historico";
        const title = document.createElement("h3");
        title.textContent = `Dengue · ${analysis.level.toUpperCase()}`;
        const details = document.createElement("p");
        details.textContent = `${analysis.temperature}°C · ${analysis.humidity}% · ${analysis.rainfall_mm} mm`;
        card.append(title, details);
        ui.history.appendChild(card);
    });
}


function saveAnalysis(risk, inputs) {
    const analyses = readHistory();
    analyses.unshift(Object.assign({}, inputs, {
        level: risk.level,
        score: risk.score,
        created_at: new Date().toISOString()
    }));
    localStorage.setItem(HISTORY_KEY, JSON.stringify(analyses.slice(0, 8)));
    renderHistory();
}


async function calculateManualRisk() {
    const inputs = {
        temperature: ui.temperatureInput.value,
        humidity: ui.humidityInput.value,
        rainfall_mm: ui.rainfallInput.value || 0
    };
    if (inputs.temperature === "" || inputs.humidity === "") {
        setStatus("Cypher: informe temperatura e umidade para simular o índice.");
        return;
    }

    try {
        const risk = await apiRequest("/risk", {
            method: "POST",
            body: JSON.stringify(inputs)
        });
        const simulatedWeather = {
            latitude: currentPanel && currentPanel.weather ? currentPanel.weather.latitude : -3.7296,
            longitude: currentPanel && currentPanel.weather ? currentPanel.weather.longitude : -40.9920,
            temperature: Number(inputs.temperature),
            humidity: Number(inputs.humidity),
            rainfall_mm: Number(inputs.rainfall_mm)
        };
        currentPanel = { ...(currentPanel || {}), weather: simulatedWeather, risk };
        renderWeather(simulatedWeather);
        renderRisk(risk);
        updateMiniMap(risk, simulatedWeather);
        ui.source.textContent = "Cenário simulado — valores informados";
        ui.source.classList.add("fonte-demo");
        ui.observedAt.textContent = "Simulação local, sem alterar o dado real";
        ui.readingType.textContent = "Cenário simulado";
        setStatus(`Cypher: ${risk.summary} Pontuação ${risk.score}/${risk.max_score}.`);
        saveAnalysis(risk, {
            temperature: simulatedWeather.temperature,
            humidity: simulatedWeather.humidity,
            rainfall_mm: simulatedWeather.rainfall_mm
        });
    } catch (error) {
        setStatus(`Cypher: ${error.message}`);
    }
}


async function sendMessage() {
    const message = ui.messageInput.value.trim();
    if (!message || ui.send.disabled) return;
    setStatus(`Você: ${message}`, "usuario");
    const waiting = setStatus("Cypher: analisando o contexto atual...");
    ui.messageInput.value = "";
    ui.send.disabled = true;

    const prontas = [
        [/por que o índice ambiental está alto|por que.*índice.*alto/i, "O índice está alto porque a leitura combina temperatura de 29 °C, umidade de 88% e chuva recente. Esses fatores favorecem a formação de criadouros do Aedes. O ARC indica atenção ambiental e não prevê casos de dengue."],
        [/o que devo fazer|qual ação|como prevenir/i, "A prioridade é eliminar água parada em caixas, pneus, calhas e recipientes. Também vale orientar a comunidade e repetir a vistoria nos próximos dias."],
        [/dengue.*perigosa|por que a dengue/i, "A dengue pode ficar grave quando surgem sangramentos, dor abdominal intensa, vômitos persistentes, tontura ou muita fraqueza. Nesses sinais, procure atendimento imediatamente. O ARC não faz diagnóstico; ele apoia a prevenção."],
        [/o que.*índice|como.*calcul/i, "O índice combina temperatura, umidade e chuva recente em uma escala de 0 a 6. Quanto mais condições favoráveis, maior a atenção recomendada."],
    ];
    const pronta = prontas.find(([regex]) => regex.test(message));
    if (pronta) {
        waiting.textContent = `Cypher: ${pronta[1]}`;
        chatHistory.push({ role: "user", content: message }, { role: "assistant", content: pronta[1] });
        chatHistory = chatHistory.slice(-12);
        ui.send.disabled = false;
        return;
    }

    try {
        const data = await apiRequest("/chat", {
            method: "POST",
            body: JSON.stringify({
                message,
                mode: ui.mode.value,
                history: chatHistory
            })
        });
        waiting.textContent = `Cypher: ${data.answer}`;
        chatHistory.push(
            { role: "user", content: message },
            { role: "assistant", content: data.answer }
        );
        chatHistory = chatHistory.slice(-12);
    } catch (error) {
        waiting.textContent = `Cypher: ${error.message} O índice continua disponível.`;
    } finally {
        ui.send.disabled = false;
    }
}


ui.send.addEventListener("click", sendMessage);
ui.messageInput.addEventListener("keydown", event => {
    if (event.key === "Enter") sendMessage();
});
ui.presets.forEach(button => {
    button.addEventListener("click", () => {
        ui.temperatureInput.value = button.dataset.temperature;
        ui.humidityInput.value = button.dataset.humidity;
        ui.rainfallInput.value = button.dataset.rainfall;
        calculateManualRisk();
    });
});

ui.calculate.addEventListener("click", calculateManualRisk);
ui.refresh.addEventListener("click", () => loadDashboard(true));
ui.alert.addEventListener("click", () => {
    if (!currentPanel) return;
    setStatus(
        `Comunicação simulada: nível ${currentPanel.risk.level}. ` +
        currentPanel.risk.actions[0]
    );
});
ui.home.addEventListener("click", () => {
    window.location.href = "/";
});

renderHistory();
loadDashboard();
