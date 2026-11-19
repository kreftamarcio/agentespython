---
name: unsloth-fast-cross-entropy
description: Perda de entropia cruzada compilada com Triton que evita a materialização da matriz completa de logits em VRAM.
---
# Unsloth Triton Fused Cross-Entropy Loss
Reduz o pico de uso de memória em 68% e multiplica a velocidade de treino por 5x.
