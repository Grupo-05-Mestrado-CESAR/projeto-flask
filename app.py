from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import os
import re

"""
Grupo 05
Integrantes:
    - Albert Sevy
    - Rodrigo Carvalho
    - Gilson Jesus
    - Silvio Romero
    - Lucas Gabriel
"""


app = Flask(__name__)

PASTA_DADOS = os.path.join(app.root_path, "data")
ARQUIVO_CSV = os.path.join(PASTA_DADOS, "dados.csv")
CAMPOS = ["nome", "idade", "telefone", "endereco", "hobby"]


def garantir_csv():
    """Cria data/dados.csv com o cabeçalho, se ainda não existir."""
    os.makedirs(PASTA_DADOS, exist_ok=True)
    if not os.path.exists(ARQUIVO_CSV):
        pd.DataFrame(columns=CAMPOS).to_csv(ARQUIVO_CSV, index=False)


def validar(dados):
    """Valida e normaliza os dados do formulário. Retorna a mensagem de erro ou None."""
    if any(not valor for valor in dados.values()):
        return "Preencha todos os campos."

    if len(dados["nome"]) < 2 or any(c.isdigit() for c in dados["nome"]):
        return "Nome inválido: use ao menos 2 letras e nenhum número."

    if not dados["idade"].isdigit() or not 0 <= int(dados["idade"]) <= 130:
        return "Idade deve ser um número inteiro entre 0 e 130."

    # Aceita (11) 91234-5678, 11912345678, 81 3333-4444 etc.: DDD + 8 ou 9 dígitos
    if not re.fullmatch(r"[\d\s()+-]+", dados["telefone"]):
        return "Telefone inválido: use apenas números, espaços, parênteses e hífen."
    digitos = re.sub(r"\D", "", dados["telefone"])
    if len(digitos) not in (10, 11) or digitos[0] == "0":
        return "Telefone inválido: informe DDD + número, ex.: (11) 91234-5678."
    if len(digitos) == 11 and digitos[2] != "9":
        return "Celular inválido: o número com 9 dígitos deve começar com 9."
    dados["telefone"] = f"({digitos[:2]}) {digitos[2:-4]}-{digitos[-4:]}"

    if len(dados["endereco"]) < 5:
        return "Endereço muito curto."

    return None


@app.route("/")
def index():
    return render_template("index.html", salvo=request.args.get("salvo"))


@app.route("/salvar", methods=["POST"])
def salvar():
    dados = {campo: request.form.get(campo, "").strip() for campo in CAMPOS}

    erro = validar(dados)
    if erro:
        return render_template("index.html", erro=erro, dados=dados), 400

    garantir_csv()
    # Acrescenta no fim do arquivo, sem apagar os registros anteriores
    pd.DataFrame([dados]).to_csv(ARQUIVO_CSV, mode="a", header=False, index=False)

    return redirect(url_for("index", salvo=1))


@app.route("/cadastros")
def cadastros():
    garantir_csv()
    # dtype=str mantém o texto como foi salvo (ex.: idade e telefone não viram número)
    registros = pd.read_csv(ARQUIVO_CSV, dtype=str, keep_default_na=False).to_dict("records")
    return render_template("cadastros.html", registros=registros)


garantir_csv()

if __name__ == "__main__":
    app.run(debug=True)
