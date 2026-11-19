#!/usr/bin/env python3
"""Snippets Python extraídos da skill kaggle-ai"""

# --- Snippet #1 ---
import kagglehub

# Download direto de modelos gratuitos com autenticação ativa
path = kagglehub.model_download("google/gemma-4")
print(f"Pesos prontos em: {path}")

