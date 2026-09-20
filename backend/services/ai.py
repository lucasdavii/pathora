"""Assistente explicativa; o cálculo de risco não depende da IA generativa."""

import requests
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent.parent

def _project_context():
    parts = []
    for name in ("identidade.txt", "base_conhecimento.txt"):
        try:
            parts.append((BACKEND_DIR / name).read_text(encoding="utf-8").strip())
        except OSError:
            continue
    return "\n\n".join(parts)


SYSTEM_PROMPT = """
Você é a Cypher, assistente educativa da ARC.
O ARC monitora condições ambientais relacionadas ao Aedes aegypti em Tianguá.
Explique resultados com linguagem simples, objetiva e responsável.
Nunca diga que o índice prevê casos ou confirma uma epidemia.
Nunca invente números, fontes ou integrações.
O índice é ambiental e não substitui vigilância oficial ou atendimento de saúde.
Se houver sintomas, oriente procurar um serviço de saúde.
Responda em português do Brasil, normalmente em até cinco linhas.
Responda exatamente ao que a pessoa perguntou, sem frases genéricas de abertura.
Use os dados da leitura atual quando forem relevantes e diferencie claramente risco ambiental de diagnóstico.
Quando perguntarem sobre dengue, explique de forma concreta: dengue pode evoluir para quadros graves por sangramentos, choque e comprometimento de órgãos; cite sinais de alarme e oriente procurar atendimento, sem alarmismo.
Não repita a pergunta, não invente dados e não diga apenas que “as condições estão em nível alto”.
""".strip()


def _clean_history(history):
    clean = []
    if not isinstance(history, list):
        return clean
    for item in history[-12:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = str(item.get("content", "")).strip()[:1500]
        if role in {"user", "assistant"} and content:
            clean.append({"role": role, "content": content})
    return clean


def _messages(message, history, context):
    system = f"{SYSTEM_PROMPT}\n\n{_project_context()}\n\nCONTEXTO ATUAL DO PAINEL:\n{context}"
    result = [{"role": "system", "content": system}, *_clean_history(history)]
    if not result or result[-1].get("content") != message:
        result.append({"role": "user", "content": message})
    return result


def _ask_ollama(messages, config):
    response = requests.post(
        "http://127.0.0.1:11434/api/chat",
        json={
            "model": config["OLLAMA_MODEL"],
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.3, "num_predict": 220},
        },
        timeout=config["REQUEST_TIMEOUT"],
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()


def _ask_groq(messages, config):
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {config['GROQ_API_KEY']}"},
        json={
            "model": config["GROQ_MODEL"],
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 250,
        },
        timeout=config["REQUEST_TIMEOUT"],
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def _ask_gemini(messages, config):
    contents = []
    for item in messages[1:]:
        contents.append({
            "role": "user" if item["role"] == "user" else "model",
            "parts": [{"text": item["content"]}],
        })
    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{config['GEMINI_MODEL']}:generateContent",
        params={"key": config["GEMINI_API_KEY"]},
        json={
            "contents": contents,
            "systemInstruction": {"parts": [{"text": messages[0]["content"]}]},
            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 300},
        },
        timeout=config["REQUEST_TIMEOUT"],
    )
    response.raise_for_status()
    return response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


def _ask_local(message, context):
    normalized = message.lower()
    if "sintoma" in normalized or "doente" in normalized:
        return ("O ARC não realiza diagnóstico. Em caso de sintomas, procure uma "
                "unidade de saúde e evite automedicação. O painel serve apenas para prevenção ambiental.")
    if "preven" in normalized or "ação" in normalized or "fazer" in normalized:
        return ("A ação prioritária é eliminar água parada e vistoriar recipientes, calhas e áreas externas. "
                "Depois, acompanhe as próximas leituras e reforce a orientação na comunidade.")
    return (f"Nesta leitura, {context} O nível resulta da combinação de temperatura, umidade e chuva. "
            "É um índice ambiental de atenção ambiental, não uma previsão de casos.")


def answer_question(message, history, mode, context, config):
    message = str(message or "").strip()
    if not message:
        raise ValueError("Digite uma pergunta antes de enviar.")
    if len(message) > 1500:
        raise ValueError("A pergunta deve ter no máximo 1.500 caracteres.")

    messages = _messages(message, history, context)
    providers = {
        "local": lambda: _ask_local(message, context),
        "ollama": lambda: _ask_ollama(messages, config),
        "groq": lambda: _ask_groq(messages, config),
        "gemini": lambda: _ask_gemini(messages, config),
    }
    if mode == "auto":
        candidates = []
        if config["GEMINI_API_KEY"]:
            candidates.append(providers["gemini"])
        if config["GROQ_API_KEY"]:
            candidates.append(providers["groq"])
        if config["OLLAMA_MODEL"]:
            candidates.append(providers["ollama"])
        for provider in candidates:
            try:
                return provider()
            except (requests.RequestException, KeyError, IndexError, TypeError):
                continue
        return "Modo de contingência: " + _ask_local(message, context)

    if mode not in providers:
        raise ValueError("Modo de IA inválido.")
    if mode == "groq" and not config["GROQ_API_KEY"]:
        raise RuntimeError("Groq não está configurada.")
    if mode == "gemini" and not config["GEMINI_API_KEY"]:
        raise RuntimeError("Gemini não está configurada.")

    try:
        return providers[mode]()
    except (requests.RequestException, KeyError, IndexError, TypeError):
        return ("O provedor selecionado está indisponível agora. " + _ask_local(message, context))
