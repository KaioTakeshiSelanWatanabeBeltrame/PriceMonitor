# PriceMonitor - Sistema de Monitoramento de Precos

Aplicacao web para monitorar precos de produtos em e-commerce, coletar historico e apoiar decisoes de compra e venda com base em variacoes ao longo do tempo.

## Descricao do Projeto

O PriceMonitor automatiza a coleta de dados nao estruturados da web (web scraping), transforma em informacao util e disponibiliza via API + dashboard.

### Objetivos

- Monitorar precos de produtos automaticamente
- Armazenar historico de precos
- Identificar variacoes e oportunidades
- Exibir dados de forma visual (dashboard)

### Problema que Resolve

Consumidores e empresas normalmente nao possuem visibilidade clara sobre:

- quando um produto esta realmente barato
- como o preco varia ao longo do tempo

O sistema resolve isso com dados historicos e automacao da coleta.

## Arquitetura

```text
PriceMonitor/
|- backend/
|  |- app/
|  |  |- main.py               # Inicializacao FastAPI
|  |  |- database.py           # Conexao com banco (SQLAlchemy)
|  |  |- models.py             # Modelos ORM
|  |  |- schemas.py            # Schemas de validacao (Pydantic)
|  |  |- routes/
|  |  |  |- products.py        # Endpoints de produtos
|  |  |- services/
|  |     |- scraper_service.py # Integracao API <-> scraping
|  |- scrapers/
|  |  |- simple_scraper.py     # Coleta e parsing de preco
|  |- run_scraper.py           # Script para execucao manual/cron
|  |- requirements.txt
|  |- .env.example
|- frontend/
|  |- src/
|  |  |- App.jsx               # Dashboard React
|  |  |- api.js                # Cliente HTTP da API
|  |  |- styles.css            # Estilos da interface
|  |- index.html
|  |- package.json
|  |- vite.config.js
|  |- .env.example
|- .gitignore
|- README.md
```

## Tecnologias Utilizadas

### Backend

- FastAPI
- SQLAlchemy
- Pydantic

### Scraping

- BeautifulSoup
- requests
- (opcional) Selenium para sites dinamicos
- Estrategia por dominio (Mercado Livre e Amazon BR) com fallback generico

### Banco de Dados

- SQLite (padrao local)
- PostgreSQL (recomendado para producao)

### Frontend

- React
- Vite

### Agendamento

- Cron (Linux) ou Agendador de Tarefas (Windows)

## Funcionamento do Sistema

1. Usuario cadastra um produto (nome + URL)
2. Sistema armazena produto no banco
3. Scraping coleta preco atual (manual ou agendado)
4. Preco atual e salvo no produto
5. Novo registro e salvo no historico de precos
6. Frontend exibe preco atual e historico

## Diferenciais

- Arquitetura modular (scraper, API e frontend separados)
- API pronta para escalar com novos endpoints
- Historico persistente para analise temporal
- Fluxo de coleta manual e automatizada
- Dashboard com grafico de tendencia de preco
- Alertas de variacao percentual configuraveis

## Como Rodar o Projeto

## 1) Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

API em: `http://127.0.0.1:8000`

Swagger: `http://127.0.0.1:8000/docs`

### Endpoints principais

- `POST /products` -> cadastra produto
- `GET /products` -> lista produtos
- `GET /products/{id}` -> detalhes do produto
- `GET /products/{id}/history` -> historico de precos
- `POST /products/{id}/scrape` -> executa scraping imediato

## 2) Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

App em: `http://localhost:5173`

## 3) Scraping em lote (manual/cron)

```bash
cd backend
.venv\Scripts\activate
python run_scraper.py
```

## 4) Testes automatizados (backend)

```bash
cd backend
.venv\Scripts\activate
pytest -q
```

## Agendamento (exemplo)

- Linux Cron: executar `python run_scraper.py` periodicamente
- Windows Task Scheduler: criar tarefa para rodar o mesmo comando

## Melhorias Recomendadas (Roadmap)

- Seletores por dominio para scraping mais preciso
- Fila assicrona para coletas em escala (Celery/RQ)
- Alertas de preco por email/Telegram
- Grafico temporal no frontend
- Autenticacao de usuarios
- Testes automatizados (unitario + integracao)
