import json
import os
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = 'chave_secreta_gw_portas_teste' # Necessário para usar sessões

SENHA_ADMIN = "gwadmin123"
ARQUIVO_JSON = 'dados_wpc.json'

def ler_dados():
    # Garante que o arquivo existe antes de ler
    if not os.path.exists(ARQUIVO_JSON):
        return {"oferta_ativa": False, "preco_antigo": "", "preco_atual": "", "texto_economia": "", "texto_estoque": ""}
    with open(ARQUIVO_JSON, 'r', encoding='utf-8') as f:
        return json.load(f)

@app.get("/")
def index():
    dados = ler_dados()
    return render_template("index.html", dados_wpc=dados)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    # Se não estiver logado, mostra a tela de login
    if not session.get('logado'):
        return render_template("admin.html", logado=False)

    # Se estiver logado, mostra o painel com os dados atuais
    dados = ler_dados()
    return render_template("admin.html", logado=True, dados=dados)

@app.post("/login")
def login():
    senha_digitada = request.form.get("senha")
    if senha_digitada == SENHA_ADMIN:
        session['logado'] = True
        return redirect(url_for('admin'))
    else:
        flash("Senha incorreta. Tente novamente.")
        return redirect(url_for('admin'))

@app.get("/logout")
def logout():
    session.pop('logado', None)
    return redirect(url_for('admin'))

@app.post("/admin/salvar")
def salvar_dados():
    if not session.get('logado'):
        return redirect(url_for('admin'))

    # Captura os dados do formulário
    novos_dados = {
        "oferta_ativa": request.form.get("oferta_ativa") == "on",
        "preco_antigo": request.form.get("preco_antigo"),
        "preco_atual": request.form.get("preco_atual"),
        "texto_economia": request.form.get("texto_economia"),
        "texto_estoque": request.form.get("texto_estoque")
    }

    # Salva no arquivo JSON
    with open(ARQUIVO_JSON, 'w', encoding='utf-8') as f:
        json.dump(novos_dados, f, ensure_ascii=False, indent=4)

    flash("Dados atualizados com sucesso!")
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)