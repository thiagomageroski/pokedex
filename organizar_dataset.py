import os
import re
import shutil

POKEMON_ORDEM = [
    "Starmie",
    "Mr_Mime",
    "Scyther",
    "Jynx",
    "Electabuzz",
    "Magmar",
    "Pinsir",
    "Tauros",
    "Magikarp",
    "Gyarados",
    "Lapras",
    "Ditto",
    "Eevee",
    "Vaporeon",
    "Jolteon",
]

IMAGENS_POR_POKEMON = 120
PASTA_ORIGEM = "imagens_brutas"
PASTA_DESTINO = "dataset"
EXTENSOES_VALIDAS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def extrair_numero(nome_arquivo: str):
    nome_sem_ext = os.path.splitext(nome_arquivo)[0]
    match = re.search(r"\d+", nome_sem_ext)
    return int(match.group()) if match else None


def descobrir_pokemon(numero: int):
    if numero < 1 or numero > len(POKEMON_ORDEM) * IMAGENS_POR_POKEMON:
        return None
    indice = (numero - 1) // IMAGENS_POR_POKEMON
    return POKEMON_ORDEM[indice]


def main():
    if not os.path.isdir(PASTA_ORIGEM):
        print(f"❌ Pasta '{PASTA_ORIGEM}' não encontrada.")
        print(f"   Crie ela e coloque suas 1800 imagens numeradas dentro.")
        return

    for pokemon in POKEMON_ORDEM:
        os.makedirs(os.path.join(PASTA_DESTINO, pokemon), exist_ok=True)

    arquivos = [
        f for f in os.listdir(PASTA_ORIGEM)
        if f.lower().endswith(EXTENSOES_VALIDAS)
    ]

    print(f"🔍 Encontradas {len(arquivos)} imagens em '{PASTA_ORIGEM}'.")
    print(f"📂 Distribuindo em '{PASTA_DESTINO}/'...\n")

    movidos = 0
    ignorados = 0
    contagem = {p: 0 for p in POKEMON_ORDEM}

    for arquivo in arquivos:
        numero = extrair_numero(arquivo)
        if numero is None:
            ignorados += 1
            continue

        pokemon = descobrir_pokemon(numero)
        if pokemon is None:
            ignorados += 1
            continue

        origem = os.path.join(PASTA_ORIGEM, arquivo)
        destino = os.path.join(PASTA_DESTINO, pokemon, arquivo)
        shutil.copy2(origem, destino)
        movidos += 1
        contagem[pokemon] += 1

    print("✅ Organização concluída!\n")
    print("Resumo por Pokémon:")
    for pokemon, qtd in contagem.items():
        status = "✓" if qtd == IMAGENS_POR_POKEMON else "⚠"
        print(f"  {status} {pokemon:<12} -> {qtd} imagens")

    print(f"\nTotal copiado: {movidos}")
    if ignorados:
        print(f"Ignorados (sem número válido): {ignorados}")


if __name__ == "__main__":
    main()
