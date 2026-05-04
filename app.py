import os
import json
import uuid
import numpy as np
from flask import Flask, render_template, request, jsonify, url_for
from PIL import Image
from werkzeug.utils import secure_filename
import tensorflow as tf

PASTA_UPLOADS = os.path.join("static", "uploads")
PASTA_MODELO = "model_data"
TAMANHO_IMG = 96
EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "webp", "bmp"}
TAMANHO_MAX_MB = 8

os.makedirs(PASTA_UPLOADS, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = PASTA_UPLOADS
app.config["MAX_CONTENT_LENGTH"] = TAMANHO_MAX_MB * 1024 * 1024

print("📦 Carregando modelo CNN...")
modelo = tf.keras.models.load_model(os.path.join(PASTA_MODELO, "pokedex_model.h5"))

with open(os.path.join(PASTA_MODELO, "class_names.json"), "r", encoding="utf-8") as f:
    NOMES_CLASSES = json.load(f)

with open("pokemon_data.json", "r", encoding="utf-8") as f:
    DADOS_POKEMON = json.load(f)

print(f"✅ Modelo carregado. Classes: {NOMES_CLASSES}")

def extensao_permitida(nome_arquivo: str) -> bool:
    return "." in nome_arquivo and nome_arquivo.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS


def extrair_rgb_e_preparar(caminho_imagem: str) -> np.ndarray:

    imagem = Image.open(caminho_imagem).convert("RGB")
    imagem = imagem.resize((TAMANHO_IMG, TAMANHO_IMG), Image.LANCZOS)
    array_rgb = np.array(imagem, dtype=np.float32)
    array_normalizado = array_rgb / 255.0
    return np.expand_dims(array_normalizado, axis=0)


def formatar_nome(nome_classe: str) -> str:
    return nome_classe.replace("_", ". ") if nome_classe == "Mr_Mime" else nome_classe

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    if "imagem" not in request.files:
        return jsonify({"erro": "Nenhuma imagem enviada."}), 400

    arquivo = request.files["imagem"]
    if arquivo.filename == "":
        return jsonify({"erro": "Nome de arquivo vazio."}), 400

    if not extensao_permitida(arquivo.filename):
        return jsonify({"erro": "Formato não suportado. Use PNG, JPG, JPEG, WEBP ou BMP."}), 400

    nome_seguro = secure_filename(arquivo.filename)
    extensao = nome_seguro.rsplit(".", 1)[1]
    nome_unico = f"{uuid.uuid4().hex}.{extensao}"
    caminho_completo = os.path.join(app.config["UPLOAD_FOLDER"], nome_unico)
    arquivo.save(caminho_completo)

    try:
        tensor_rgb = extrair_rgb_e_preparar(caminho_completo)

        previsoes = modelo.predict(tensor_rgb, verbose=0)[0]
        idx_top = int(np.argmax(previsoes))
        confianca = float(previsoes[idx_top]) * 100
        nome_classe = NOMES_CLASSES[idx_top]

        top_3_indices = np.argsort(previsoes)[-3:][::-1]
        top_3 = [
            {
                "nome": formatar_nome(NOMES_CLASSES[i]),
                "confianca": round(float(previsoes[i]) * 100, 2),
            }
            for i in top_3_indices
        ]

        dados = DADOS_POKEMON.get(nome_classe, {})

        resposta = {
            "sucesso": True,
            "imagem_url": url_for("static", filename=f"uploads/{nome_unico}"),
            "nome": formatar_nome(nome_classe),
            "numero": dados.get("numero", "?"),
            "tipo": dados.get("tipo", []),
            "categoria": dados.get("categoria", ""),
            "altura": dados.get("altura", ""),
            "peso": dados.get("peso", ""),
            "descricao": dados.get("descricao", "Descrição não disponível."),
            "confianca": round(confianca, 2),
            "top_3": top_3,
        }
        return jsonify(resposta)

    except Exception as e:
        return jsonify({"erro": f"Erro ao processar imagem: {str(e)}"}), 500


@app.errorhandler(413)
def arquivo_grande(_):
    return jsonify({"erro": f"Arquivo muito grande. Máximo: {TAMANHO_MAX_MB}MB."}), 413


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
