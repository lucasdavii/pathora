# Arquitetura

## Visão geral

Uma única aplicação Flask entrega as páginas e expõe `/api/**`.

```text
Navegador
   | fetch /api
   v
Flask: rotas HTTP
   |
   +-- serviço de risco (regra determinística)
   +-- serviço climático (Open-Meteo + cache + fallback)
   +-- serviço de IA (explicação opcional)
```

## Separação de responsabilidades

- `routes/api.py`: valida HTTP e formata respostas.
- `services/risk.py`: calcula o índice sem Flask ou rede.
- `services/weather.py`: consulta clima e identifica o fallback.
- `services/ai.py`: conversa com provedores, sem decidir o nível de atenção.
- `frontend/javascript/api.js`: único cliente HTTP do navegador.

## Decisões do MVP

O recorte é dengue em Tianguá. Ampliar doenças ou cidades antes de validar a
regra atual criaria uma aparência de escala sem evidência.

O clima fica em cache por dez minutos. Se a API externa falhar, o painel usa um
cenário fixo e mostra “modo demonstração”; nunca apresenta o fallback como dado
real.

A IA generativa não calcula o índice. Assim, a demonstração central continua
funcionando se o provedor estiver indisponível.

## Segurança

Chaves de IA permanecem no backend. A configuração Firebase presente no
frontend é a configuração pública do SDK; as regras do Firestore ainda precisam
ser versionadas e auditadas antes de uso com dados reais.
