# ARC — Análise de Risco Climático

![Logo ARC](frontend/imgs/arc-logo-horizontal-v2.png)

O ARC ajuda equipes municipais a transformar dados climáticos em prioridades de prevenção da dengue. No recorte atual, acompanha Tianguá (CE), calcula um índice ambiental explicável e mostra os fatores e ações associados a cada nível de atenção.

> O índice indica condições ambientais favoráveis à proliferação do mosquito. Ele não prevê casos, não diagnostica dengue e não substitui a vigilância epidemiológica.

## O produto

A proposta é oferecer às secretarias municipais de saúde uma leitura simples para apoiar a rotina de prevenção: **dados climáticos → índice de atenção → explicação → ação recomendada**. Gestores e agentes de endemias são os usuários previstos. O próximo passo comercial é testar o fluxo com uma equipe municipal e medir se ele ajuda a priorizar vistorias e comunicação preventiva.

Este repositório contém a versão demonstrável desse fluxo. Uma assinatura por município, com implantação e suporte, é uma hipótese de modelo de negócio; ainda não há preço definido, contrato ou resultado de campo validado.

## O que funciona hoje

- Painel com temperatura, umidade e chuva obtidas da Open-Meteo, com fonte e horário.
- Índice determinístico de 0 a 6 pontos, com níveis baixo, médio e alto, fatores e ações preventivas.
- Simulação de cenários sem alterar a leitura climática principal.
- Mapa de Tianguá e histórico de simulações salvo no navegador.
- Cypher para explicar leituras. Gemini, Groq e Ollama são opcionais; perguntas de demonstração têm respostas locais estáveis.
- Dados de contingência identificados quando a consulta climática falha.

O recorte atual é **uma cidade e uma doença**. Relatórios operacionais, expansão territorial e integração com a rotina de uma secretaria dependem de validação posterior.

## Demonstração local

Requer Python 3.10 ou superior.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp backend/.env.example backend/.env
python3 -m backend.app
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). A página é servida pelo mesmo Flask que fornece a API; abrir somente o HTML no Live Server pode deixar recursos do painel sem backend.

As chaves `GEMINI_API_KEY` e `GROQ_API_KEY` podem ser configuradas em `backend/.env`. O Ollama exige o serviço local em execução. Sem provedores de IA disponíveis, o cálculo do índice e a simulação continuam funcionando. **Nunca publique `backend/.env`**.

Para testar:

```bash
pytest -q
```

## Estrutura

```text
backend/              Flask, API, regra de risco, clima e Cypher
frontend/html/        páginas da landing e da aplicação
frontend/css/         identidade visual e responsividade
frontend/javascript/  interações, mapa e cliente HTTP
frontend/imgs/        logos e demais imagens
docs/                 arquitetura, contrato da API e contexto do edital
tests/                testes do índice e da API
```

## Equipe

Lucas Davi e Pedro Cauã.
