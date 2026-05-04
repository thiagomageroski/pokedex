import os
from PIL import Image

PASTA_DATASET = "dataset"

removidas = 0
total = 0
problemas = []

print("🔍 Validando todas as imagens do dataset...\n")

for pasta_pokemon in sorted(os.listdir(PASTA_DATASET)):
    caminho_pasta = os.path.join(PASTA_DATASET, pasta_pokemon)
    if not os.path.isdir(caminho_pasta):
        continue

    arquivos = os.listdir(caminho_pasta)
    invalidas_pasta = 0

    for arquivo in arquivos:
        caminho = os.path.join(caminho_pasta, arquivo)
        total += 1

        try:
            with Image.open(caminho) as img:
                img.verify()

            with Image.open(caminho) as img:
                img.convert("RGB").load()

        except Exception as e:
            print(f"   ❌ {pasta_pokemon}/{arquivo}: {type(e).__name__}")
            problemas.append(caminho)
            os.remove(caminho)
            removidas += 1
            invalidas_pasta += 1

    if invalidas_pasta == 0:
        print(f"   ✅ {pasta_pokemon}: todas OK ({len(arquivos)} imagens)")
    else:
        print(f"   ⚠️  {pasta_pokemon}: {invalidas_pasta} removidas")

print(f"\n📊 Total verificado: {total}")
print(f"🗑️  Removidas: {removidas}")
print(f"✨ Imagens válidas restantes: {total - removidas}")

if removidas > 0:
    print(f"\n⚠️  {removidas} imagens corrompidas foram REMOVIDAS.")
    print("Agora você pode rodar: python treinar_modelo.py")