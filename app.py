import json
import os
from datetime import timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'chave_secreta_gw_portas_teste' 

# Configuração de Expiração da Sessão (15 minutos)
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=15)

ARQUIVO_JSON = 'dados_wpc.json'
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def ler_dados():
    if not os.path.exists(ARQUIVO_JSON):
        # Fallback seguro incluindo as chaves de autenticação
        return {
            "oferta_ativa": False, "preco_antigo": "", "preco_atual": "", 
            "texto_economia": "", "texto_estoque": "",
            "aviso_ativo": False, "aviso_texto": "",
            "foto_galeria_1": "", "foto_galeria_2": "", "foto_galeria_3": "",
            "senha_admin": "gwadmin123", 
            "pergunta_secreta": "Qual o nome do seu primeiro animal de estimação?", 
            "resposta_secreta": "rex"
        }
    with open(ARQUIVO_JSON, 'r', encoding='utf-8') as f:
        return json.load(f)

@app.get("/")
def index():
    dados = ler_dados()
    return render_template("index.html", dados_wpc=dados)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get('logado'):
        dados = ler_dados()
        return render_template("admin.html", 
                               logado=False, 
                               pergunta=dados.get("pergunta_secreta", ""),
                               recuperando=session.get('recuperando_senha', False))
    dados = ler_dados()
    return render_template("admin.html", logado=True, dados=dados)

@app.post("/login")
def login():
    dados = ler_dados()
    senha_digitada = request.form.get("senha")
    
    if senha_digitada == dados.get("senha_admin"):
        session.permanent = True 
        session['logado'] = True
        session.pop('tentativas_pin', None) 
        return redirect(url_for('admin'))
    else:
        flash("Senha incorreta. Tente novamente.")
        return redirect(url_for('admin'))

@app.get("/logout")
def logout():
    session.clear() 
    return redirect(url_for('admin'))

@app.post("/recuperar-senha")
def recuperar_senha():
    dados = ler_dados()
    resposta_digitada = request.form.get("resposta_secreta", "").strip().lower()
    resposta_correta = dados.get("resposta_secreta", "").strip().lower()
    
    if 'tentativas_pin' not in session:
        session['tentativas_pin'] = 0

    if resposta_digitada == resposta_correta and resposta_correta != "":
        session['recuperando_senha'] = True
        session['tentativas_pin'] = 0
        flash("Identidade confirmada. Crie sua nova senha.")
    else:
        session['tentativas_pin'] += 1
        if session['tentativas_pin'] >= 3:
            flash("Muitas tentativas incorretas. Acesso bloqueado temporariamente.")
            session.clear() 
        else:
            flash(f"Resposta incorreta. Tentativa {session['tentativas_pin']} de 3.")
    return redirect(url_for('admin'))

@app.post("/salvar-nova-senha")
def salvar_nova_senha():
    if not session.get('recuperando_senha'):
        return redirect(url_for('admin'))
    
    nova_senha = request.form.get("nova_senha")
    if nova_senha:
        dados = ler_dados()
        dados['senha_admin'] = nova_senha
        with open(ARQUIVO_JSON, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)
        
        session.clear() 
        flash("Senha alterada com sucesso! Faça login novamente.")
    return redirect(url_for('admin'))

@app.post("/admin/salvar")
def salvar_dados():
    if not session.get('logado'):
        return redirect(url_for('admin'))

    dados_atuais = ler_dados()

    def processar_foto(campo_nome, chave_json):
        arquivo = request.files.get(campo_nome)
        if arquivo and arquivo.filename != '':
            filename = secure_filename(arquivo.filename)
            arquivo.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            return f"uploads/{filename}"
        return dados_atuais.get(chave_json, "")

    foto1 = processar_foto('foto1', 'foto_galeria_1')
    foto2 = processar_foto('foto2', 'foto_galeria_2')
    foto3 = processar_foto('foto3', 'foto_galeria_3')

    # Verifica se o usuário digitou uma nova senha no painel
    nova_senha_painel = request.form.get("senha_admin")
    senha_final = nova_senha_painel if nova_senha_painel else dados_atuais.get("senha_admin", "gwadmin123")

    novos_dados = {
        "oferta_ativa": request.form.get("oferta_ativa") == "on",
        "preco_antigo": request.form.get("preco_antigo"),
        "preco_atual": request.form.get("preco_atual"),
        "texto_economia": request.form.get("texto_economia"),
        "texto_estoque": request.form.get("texto_estoque"),
        "aviso_ativo": request.form.get("aviso_ativo") == "on",
        "aviso_texto": request.form.get("aviso_texto"),
        "foto_galeria_1": foto1,
        "foto_galeria_2": foto2,
        "foto_galeria_3": foto3,
        "senha_admin": senha_final,
        "pergunta_secreta": dados_atuais.get("pergunta_secreta", ""),
        "resposta_secreta": dados_atuais.get("resposta_secreta", "")
    }

    with open(ARQUIVO_JSON, 'w', encoding='utf-8') as f:
        json.dump(novos_dados, f, ensure_ascii=False, indent=4)

    flash("Dados atualizados com sucesso!")
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)