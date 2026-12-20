<div align="center">

# ARC — Análise de Risco Climático

**Dados climáticos e prevenção da dengue**

![OBT 2026: Bronze](https://img.shields.io/badge/OBT%202026-Bronze-B87945?style=flat-square&labelColor=161B22) ![Backend: Flask](https://img.shields.io/badge/Backend-Flask-1B4675?style=flat-square&labelColor=161B22) ![Dados: Open-Meteo](https://img.shields.io/badge/Dados-Open--Meteo-22A6B3?style=flat-square&labelColor=161B22) ![Status: Protótipo](https://img.shields.io/badge/Status-Prot%C3%B3tipo-1B4675?style=flat-square&labelColor=161B22)

[Arquitetura](docs/architecture.md) · [API](docs/api.md) · [Testes](tests)

</div>

---

![Logo do ARC](frontend/imgs/arc-logo-horizontal-v2.png)

**Dados climáticos para orientar a prevenção da dengue em Tianguá, Ceará.**

**🥉 Bronze na OBT 2026 como Pathora. Após a premiação, o projeto passou a se chamar ARC.**

O ARC é um projeto estudantil que ajuda a responder a uma pergunta da vigilância municipal: **quando vale reforçar as ações de prevenção da dengue?** O protótipo reúne temperatura, umidade e chuva em um painel que mostra o nível de atenção ambiental, explica quais fatores pesaram na leitura e sugere ações como reforçar vistorias e orientar a comunidade.

## O problema

Dados climáticos ajudam a entender as condições do município, mas a equipe precisa traduzir esses números em decisões de rotina. O ARC foi pensado para agentes de endemias e gestores municipais que precisam interpretar a leitura rapidamente e definir quais ações preventivas merecem atenção.

## Da leitura à ação

1. **Consultar o clima.** O painel apresenta temperatura, umidade e chuva acumulada nas últimas 24 horas para Tianguá, com dados da Open-Meteo, fonte e horário da leitura. Em caso de falha na consulta, a interface identifica os dados de contingência.
2. **Entender o nível de atenção.** O índice soma de 0 a 2 pontos por variável. O painel apresenta a pontuação total, os fatores que contribuíram e as ações associadas. A regra está disponível no [código do índice](backend/services/risk.py).
3. **Planejar a prevenção.** A equipe pode usar a leitura para discutir quando reforçar vistorias em recipientes e áreas com água acumulada ou intensificar a comunicação preventiva.
4. **Explorar cenários.** O simulador permite alterar os valores e comparar resultados sem modificar a leitura principal. O histórico de simulações fica no navegador. O mapa situa Tianguá, e a assistente Cypher ajuda a interpretar os resultados.

| Pontuação | Nível de atenção ambiental |
| --- | --- |
| 0 a 2 | Baixo |
| 3 a 4 | Médio |
| 5 a 6 | Alto |

Em uma **simulação**, 29 °C, 75% de umidade e 3 mm de chuva nas últimas 24 horas somam **6 de 6 pontos**. O painel recomenda priorizar a vistoria de locais com água acumulada, reforçar a comunicação preventiva e acompanhar as próximas leituras.

> O índice cobre o recorte municipal de Tianguá e indica condições ambientais associadas à proliferação do mosquito. Seu uso é complementar à vigilância epidemiológica. O painel não prevê casos, identifica focos ou emite alertas oficiais.

## Sustentabilidade e impacto esperado

- **Uso responsável de recursos públicos.** O ARC foi pensado para ajudar equipes a concentrar tempo e deslocamentos em ações preventivas nos períodos de maior atenção ambiental, mantendo a rotina de prevenção ao longo do ano.
- **Adaptação local às condições climáticas.** A leitura de chuva, umidade e temperatura ajuda a incorporar as condições ambientais do município ao planejamento de vistorias e da comunicação com a comunidade.
- **Aproveitamento de dados disponíveis.** O protótipo utiliza dados meteorológicos da Open-Meteo para gerar o índice, sem exigir a instalação de sensores próprios. A regra de cálculo é consultável e pode ser discutida com a equipe de vigilância.

O protótipo já demonstra o fluxo completo, do dado climático à ação sugerida. A próxima etapa proposta é um piloto com profissionais de vigilância em Tianguá. O piloto pode medir **o tempo para identificar uma ação**, **a proporção de usuários que interpreta corretamente o nível de atenção** e **a concordância da equipe com as recomendações**. Ganhos operacionais e efeitos na saúde pública ainda precisam de validação em campo.

## Experimente o protótipo

Com Python 3.10 ou superior, execute na raiz do repositório:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp backend/.env.example backend/.env
python -m backend.app
```

Abra o [modo apresentação](http://127.0.0.1:5000/modulo-ia.html?apresentacao=1) para conferir a fonte da leitura, examinar os fatores do índice e testar um cenário no simulador. A [página inicial](http://127.0.0.1:5000/) apresenta a proposta, e o [mapa](http://127.0.0.1:5000/mapa-risco.html) mostra o recorte de Tianguá.

O Flask serve a interface e a API. O painel e o simulador funcionam sem chaves de IA. A Cypher oferece respostas locais e pode usar Gemini ou Groq com as chaves configuradas em `backend/.env`, ou Ollama com o serviço local em execução. Mantenha `backend/.env` fora do Git.

## Documentação técnica

- [Arquitetura](docs/architecture.md)
- [Contrato da API](docs/api.md)
- [Testes do índice e da API](tests)

## Testes e qualidade

```bash
python -m pytest -q
```

A suíte versionada inclui:

- [`test_risk.py`](tests/test_risk.py): níveis do índice, unidades e entradas inválidas (umidade), limites de interpretação.
- [`test_smoke.py`](tests/test_smoke.py): entrega do frontend, endpoint de saúde, cálculo manual e validação da API.

Esses testes verificam o comportamento do software; não substituem a validação epidemiológica ou em campo.

## Equipe

Lucas Davi e Pedro Cauã.
