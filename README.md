# io_hub

> *Integrante do ecossistema **MultiVerso IO · IO Santos Group** — documentação técnica mantida pelo **Agente CLIO** (`Pantheon IO · penta-spec-cli`).*

<div align="center">

**Central unificada da **IO Santos Consultoria** em **Tema Claro Aurora Glass** que integra:**

![Version](https://img.shields.io/badge/version-1.0.0-4f46e5)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES2023-F7DF1E?logo=javascript&logoColor=black)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-Tested-0A9EDC?logo=pytest&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![CLIO](https://img.shields.io/badge/CLIO_Docs-Pantheon_IO-059669)

</div>

---

## 📖 Sumário

- [Visão Geral](#-visão-geral)
- [Arquitetura & Fluxo](#-arquitetura--fluxo)
- [Stack & Tecnologias Reais](#-stack--tecnologias-reais)
- [Estrutura de Pastas](#-estrutura-de-pastas)
- [Endpoints HTTP Detectados](#-endpoints-http-detectados)
- [Variáveis de Ambiente](#-variáveis-de-ambiente)
- [Documentação Completa (`docs/`)](#-documentação-completa-docs)
- [Como Executar Localmente](#-como-executar-localmente)
- [Testes & Qualidade](#-testes--qualidade)

---

## 🌟 Visão Geral

Central unificada da **IO Santos Consultoria** em **Tema Claro Aurora Glass** que integra:

| Dimensão | Estado Mapeado no Repositório |
| :--- | :--- |
| **Stack Principal** | `Python` |
| **Versão** | `1.0.0` |
| **Base de Código** | `5` arquivo(s)-fonte · `1` arquivo(s) de teste |
| **Containerização** | Execução local nativa |
| **Endpoints / Scripts** | `14` rota(s) HTTP · `0` script(s) · `0` comando(s) CLI |

---

## 🏗️ Arquitetura & Fluxo

```mermaid
flowchart TB
    USER["Usuário / Cliente / API"]
    subgraph CORE["io_hub (Python)"]
        css["css (1 arq.)"]
        data["data (2 arq.)"]
        js["js (1 arq.)"]
    end
    USER --> css
    css --> data
    data --> js
```

---

## 🛠️ Stack & Tecnologias Reais

| Categoria / Tecnologia | Status no Repositório |
| :--- | :--- |
| **CSS3** | Detectado nos manifestos e código-fonte real |
| **FastAPI** | Detectado nos manifestos e código-fonte real |
| **HTML5** | Detectado nos manifestos e código-fonte real |
| **JavaScript** | Detectado nos manifestos e código-fonte real |
| **Pydantic** | Detectado nos manifestos e código-fonte real |
| **Pytest** | Detectado nos manifestos e código-fonte real |
| **Python** | Detectado nos manifestos e código-fonte real |

---

## 📁 Estrutura de Pastas

| Módulo | Caminho | Arquivos | Docker | Papel Identificado |
| :--- | :--- | :---: | :---: | :--- |
| **css** | `css/` | 1 | Não | Módulo `css` |
| **data** | `data/` | 2 | Não | Módulo `data` |
| **docs** | `docs/` | 2 | Não | Módulo `docs` |
| **js** | `js/` | 1 | Não | Módulo `js` |
| **tests** | `tests/` | 1 | Não | Módulo `tests` |

```text
io_hub/
├── assets/
├── css/
│   └── hub.css
├── data/
│   ├── catalog_92.json
│   ├── github_repos.json
│   └── precificacao_92_projetos.csv
├── docs/
│   ├── ARCHITECTURE.md
│   └── CONTRIBUTING.md
├── js/
│   └── hub.js
├── tests/
│   └── test_io_hub.py
├── .gitignore
├── ECOSYSTEM_ARCHITECTURE.md
├── index.html
├── pricing.py
├── README.md
└── server.py
```

---

## 🔌 Endpoints HTTP Detectados

| Método | Rota | Arquivo |
| :---: | :--- | :--- |
| `GET` | `/` | `server.py` |
| `GET` | `/api/hub/health` | `server.py` |
| `GET` | `/api/hub/pantheon/status` | `server.py` |
| `GET` | `/api/hub/projects` | `server.py` |
| `GET` | `/api/hub/pricing` | `server.py` |
| `POST` | `/api/hub/pricing/calculate` | `server.py` |
| `GET` | `/api/hub/pricing/export.csv` | `server.py` |
| `GET` | `/api/hub/inspect` | `server.py` |
| `POST` | `/api/hub/scan` | `server.py` |
| `POST` | `/api/hub/plan` | `server.py` |
| `POST` | `/api/hub/run` | `server.py` |
| `POST` | `/api/hub/audit` | `server.py` |
| `POST` | `/api/hub/rollback` | `server.py` |
| `GET` | `/api/hub/architecture` | `server.py` |

---

## 🔐 Variáveis de Ambiente

Configure estas variáveis em um arquivo `.env` local (nunca versione segredos no Git):

```env
GEMINI_API_KEY=
HEMERA_OS_DIR=
PANTHEON_IO_DIR=
PANTHEON_STANDALONE_URL=
```

---

## 📚 Documentação Completa (`docs/`)

| Guia | Descrição |
| :--- | :--- |
| [**docs/ARCHITECTURE.md**](docs/ARCHITECTURE.md) | Topologia do sistema, diagrama Mermaid, responsabilidades dos módulos e superfícies de integração. |
| [**docs/CONTRIBUTING.md**](docs/CONTRIBUTING.md) | Fluxo de contribuição, padrões de commit e checklist de validação Zero-Trust. |

---

## 💻 Como Executar Localmente

### Python

```bash
# 1. Crie e ative o ambiente virtual
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate

# 2. Instale as dependências
pip install -r requirements.txt  # ou pip install -e .
```

---

## ✅ Testes & Qualidade

```bash
python -m pytest -v
penta-spec doctor -p .
```

---

<div align="center">
Desenvolvido por <b>IO Santos Group / MultiVerso IO</b> · Documentado pelo <b>Agente CLIO (Pantheon IO)</b> em 2026-12-13 23:16 UTC
</div>
