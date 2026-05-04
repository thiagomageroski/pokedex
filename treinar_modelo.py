import os
import json
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt


PASTA_DATASET = "dataset"
PASTA_MODELO = "model_data"
TAMANHO_IMG = 96
BATCH_SIZE = 32
EPOCAS = 30
SEED = 42

os.makedirs(PASTA_MODELO, exist_ok=True)


print("🔬 Carregando imagens e extraindo valores RGB de cada pixel...")

datagen_treino = ImageDataGenerator(
    rescale=1.0 / 255.0,
    rotation_range=20,
    width_shift_range=0.15,
    height_shift_range=0.15,
    zoom_range=0.15,
    horizontal_flip=True,
    fill_mode="nearest",
    validation_split=0.2,
)

datagen_val = ImageDataGenerator(
    rescale=1.0 / 255.0,
    validation_split=0.2,
)

gerador_treino = datagen_treino.flow_from_directory(
    PASTA_DATASET,
    target_size=(TAMANHO_IMG, TAMANHO_IMG),
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    color_mode="rgb",
    subset="training",
    seed=SEED,
    shuffle=True,
)

gerador_val = datagen_val.flow_from_directory(
    PASTA_DATASET,
    target_size=(TAMANHO_IMG, TAMANHO_IMG),
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    color_mode="rgb",
    subset="validation",
    seed=SEED,
    shuffle=False,
)

class_indices = gerador_treino.class_indices
nomes_classes = [None] * len(class_indices)
for nome, idx in class_indices.items():
    nomes_classes[idx] = nome

print(f"\n✅ {len(nomes_classes)} classes detectadas: {nomes_classes}")
print(f"   Treino: {gerador_treino.samples} imagens")
print(f"   Validação: {gerador_val.samples} imagens")

with open(os.path.join(PASTA_MODELO, "class_names.json"), "w", encoding="utf-8") as f:
    json.dump(nomes_classes, f, ensure_ascii=False, indent=2)

print("\n🏗️  Construindo arquitetura da CNN...")

modelo = models.Sequential([
    layers.Input(shape=(TAMANHO_IMG, TAMANHO_IMG, 3)),

    layers.Conv2D(32, (3, 3), activation="relu", padding="same"),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),

    layers.Conv2D(64, (3, 3), activation="relu", padding="same"),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),

    layers.Conv2D(128, (3, 3), activation="relu", padding="same"),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),

    layers.Conv2D(128, (3, 3), activation="relu", padding="same"),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),

    layers.Flatten(),
    layers.Dropout(0.5),
    layers.Dense(256, activation="relu"),
    layers.BatchNormalization(),
    layers.Dropout(0.4),
    layers.Dense(len(nomes_classes), activation="softmax"),
])

modelo.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0005),
    loss="categorical_crossentropy",
    metrics=["accuracy"],
)

modelo.summary()

print("\n🚀 Iniciando treinamento...\n")

callbacks = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_accuracy", patience=8, restore_best_weights=True, verbose=1
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss", factor=0.5, patience=4, min_lr=1e-6, verbose=1
    ),
]

historico = modelo.fit(
    gerador_treino,
    epochs=EPOCAS,
    validation_data=gerador_val,
    callbacks=callbacks,
    verbose=1,
)

caminho_modelo = os.path.join(PASTA_MODELO, "pokedex_model.h5")
modelo.save(caminho_modelo)
print(f"\n💾 Modelo salvo em: {caminho_modelo}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].plot(historico.history["accuracy"], label="Treino")
axes[0].plot(historico.history["val_accuracy"], label="Validação")
axes[0].set_title("Acurácia")
axes[0].set_xlabel("Época")
axes[0].set_ylabel("Acurácia")
axes[0].legend()
axes[0].grid(True, alpha=0.3)

axes[1].plot(historico.history["loss"], label="Treino")
axes[1].plot(historico.history["val_loss"], label="Validação")
axes[1].set_title("Perda (Loss)")
axes[1].set_xlabel("Época")
axes[1].set_ylabel("Loss")
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(PASTA_MODELO, "treinamento.png"), dpi=120)
print(f"📊 Gráficos salvos em: {os.path.join(PASTA_MODELO, 'treinamento.png')}")

loss_final, acc_final = modelo.evaluate(gerador_val, verbose=0)
print(f"\n🎯 Acurácia final na validação: {acc_final * 100:.2f}%")
print(f"   Perda final na validação:   {loss_final:.4f}")
