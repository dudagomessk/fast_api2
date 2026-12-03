# API de Tutores e Pets (FastAPI + MySQL)

## Como rodar
1. Abra o `banco.sql` no MySQL Workbench e execute (cria o banco e as tabelas).
2. Copie `.env.example` para `.env` e coloque a sua senha do MySQL.
3. No terminal do VS Code:
   - `python -m venv venv`
   - Windows: `venv\Scripts\activate`
   - `pip install -r requirements.txt`
4. Rode: `uvicorn main:app --reload`
5. Teste em http://127.0.0.1:8000/docs

## Endpoints
| Método | Rota |
|---|---|
| GET | /listartutores |
| GET | /consultartutor/{id} |
| POST | /criartutor |
| PUT | /atualizatutor/{id} |
| DELETE | /excluitutor/{id} |
| GET | /listarpets |
| GET | /consultarpet/{id} |
| POST | /criarpet |
| PUT | /atualizapet/{id} |
| DELETE | /excluipet/{id} |
