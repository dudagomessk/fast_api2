import logging

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql
from schemas import PetEntrada, TutorEntrada

app = FastAPI(title="API de Tutores e Pets")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


SQL_TUTOR = "SELECT id, nome, telefone, email FROM tutores"
SQL_PET = "SELECT id, nome, especie, idade, tutor_id FROM pets"


# ------------------------------ TUTORES ------------------------------

@app.get("/listartutores")
def listar_tutores():
    sql = SQL_TUTOR + " ORDER BY id"
    tutores = executar_sql(sql, escrita=False)

    return {
        "dados": tutores,
        "sintaxesql": {"sql": sql, "parametros": []},
    }


@app.get("/consultartutor/{tutor_id}")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = SQL_TUTOR + " WHERE id = %s"
    parametros = (tutor_id,)
    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": tutores[0],
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.post("/criartutor", status_code=201)
def criar_tutor(tutor: TutorEntrada):
    sql = "INSERT INTO tutores (nome, telefone, email) VALUES (%s, %s, %s)"
    parametros = (tutor.nome, tutor.telefone, tutor.email)
    resultado = executar_sql(sql, parametros, escrita=True)

    return {
        "dados": {
            "id": resultado["id_gerado"],
            "nome": tutor.nome,
            "telefone": tutor.telefone,
            "email": tutor.email,
        },
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.put("/atualizatutor/{tutor_id}")
def atualizar_tutor(tutor: TutorEntrada, tutor_id: int = Path(gt=0)):
    sql = """
        UPDATE tutores
        SET nome = %s, telefone = %s, email = %s
        WHERE id = %s
    """.strip()
    parametros = (tutor.nome, tutor.telefone, tutor.email, tutor_id)

    # Confere se o tutor existe antes de atualizar
    if not executar_sql(SQL_TUTOR + " WHERE id = %s", (tutor_id,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    executar_sql(sql, parametros, escrita=True)

    return {
        "dados": {
            "id": tutor_id,
            "nome": tutor.nome,
            "telefone": tutor.telefone,
            "email": tutor.email,
        },
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.delete("/excluitutor/{tutor_id}")
def excluir_tutor(tutor_id: int = Path(gt=0)):
    sql = "DELETE FROM tutores WHERE id = %s"
    parametros = (tutor_id,)
    resultado = executar_sql(sql, parametros, escrita=True)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {
        "dados": {"id": tutor_id, "mensagem": "Tutor excluído"},
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


# ------------------------------- PETS --------------------------------

@app.get("/listarpets")
def listar_pets():
    sql = SQL_PET + " ORDER BY id"
    pets = executar_sql(sql, escrita=False)

    return {
        "dados": pets,
        "sintaxesql": {"sql": sql, "parametros": []},
    }


@app.get("/consultarpet/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = SQL_PET + " WHERE id = %s"
    parametros = (pet_id,)
    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": pets[0],
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.post("/criarpet", status_code=201)
def criar_pet(pet: PetEntrada):
    # O tutor do pet precisa existir
    if not executar_sql(SQL_TUTOR + " WHERE id = %s", (pet.tutor_id,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = """
        INSERT INTO pets (nome, especie, idade, tutor_id)
        VALUES (%s, %s, %s, %s)
    """.strip()
    parametros = (pet.nome, pet.especie, pet.idade, pet.tutor_id)
    resultado = executar_sql(sql, parametros, escrita=True)

    return {
        "dados": {
            "id": resultado["id_gerado"],
            "nome": pet.nome,
            "especie": pet.especie,
            "idade": pet.idade,
            "tutor_id": pet.tutor_id,
        },
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.put("/atualizapet/{pet_id}")
def atualizar_pet(pet: PetEntrada, pet_id: int = Path(gt=0)):
    if not executar_sql(SQL_PET + " WHERE id = %s", (pet_id,)):
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    if not executar_sql(SQL_TUTOR + " WHERE id = %s", (pet.tutor_id,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = """
        UPDATE pets
        SET nome = %s, especie = %s, idade = %s, tutor_id = %s
        WHERE id = %s
    """.strip()
    parametros = (pet.nome, pet.especie, pet.idade, pet.tutor_id, pet_id)
    executar_sql(sql, parametros, escrita=True)

    return {
        "dados": {
            "id": pet_id,
            "nome": pet.nome,
            "especie": pet.especie,
            "idade": pet.idade,
            "tutor_id": pet.tutor_id,
        },
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.delete("/excluipet/{pet_id}")
def excluir_pet(pet_id: int = Path(gt=0)):
    sql = "DELETE FROM pets WHERE id = %s"
    parametros = (pet_id,)
    resultado = executar_sql(sql, parametros, escrita=True)

    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {
        "dados": {"id": pet_id, "mensagem": "Pet excluído"},
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }
