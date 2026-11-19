#!/usr/bin/env python3
"""
Varredura OSINT e Web Scraping Massivo: Márcio Krefta Fontella
Executa buscas estruturadas em Serper.dev (Google BR), Tavily AI, Exa Neural, Firecrawl e GitHub.
"""

import json
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY") or os.getenv("API_3_TAVILY_KEY")
EXA_API_KEY = os.getenv("EXA_API_KEY") or os.getenv("API_4_EXA_KEY")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY") or os.getenv("API_1_FIRECRAWL_KEY")

QUERIES = [
    '"Marcio Krefta Fontella"',
    '"Márcio Krefta Fontella"',
    '"Marcio Krefta"',
    '"Márcio Krefta"',
    '"kreftamarcio"',
    '"TACO Assessoria" Marcio Krefta',
    '"TACOCLIP" Marcio Krefta',
    '"Marcio Krefta" Jusbrasil',
    '"Marcio Krefta" Escavador'
]

RESULTS = {
    "serper": {},
    "tavily": {},
    "exa": {},
    "firecrawl": {},
    "github": {}
}

SCRATCH_DIR = os.getenv("SCRATCH_DIR") or "/home/doido/.gemini/antigravity/brain/fda2d055-0d7b-4b9d-a7bb-5e4a36c3a4df/scratch"
if not os.path.exists(SCRATCH_DIR):
    SCRATCH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports")
os.makedirs(SCRATCH_DIR, exist_ok=True)

def run_serper(query):
    if not SERPER_API_KEY:
        return {"error": "No SERPER_API_KEY"}
    try:
        url = "https://google.serper.dev/search"
        headers = {"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"}
        payload = {"q": query, "gl": "br", "hl": "pt-br", "num": 10}
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        return resp.json()
    except Exception as e:
        return {"error": str(e)}

def run_tavily(query):
    if not TAVILY_API_KEY:
        return {"error": "No TAVILY_API_KEY"}
    try:
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": TAVILY_API_KEY,
            "query": query,
            "search_depth": "advanced",
            "include_answer": True,
            "max_results": 10
        }
        resp = requests.post(url, json=payload, timeout=20)
        return resp.json()
    except Exception as e:
        return {"error": str(e)}

def run_exa(query):
    if not EXA_API_KEY:
        return {"error": "No EXA_API_KEY"}
    try:
        url = "https://api.exa.ai/search"
        headers = {"x-api-key": EXA_API_KEY, "Content-Type": "application/json"}
        payload = {"query": query, "num_results": 10, "text": {"max_characters": 500}}
        resp = requests.post(url, headers=headers, json=payload, timeout=20)
        return resp.json()
    except Exception as e:
        return {"error": str(e)}

def run_firecrawl(query):
    if not FIRECRAWL_API_KEY:
        return {"error": "No FIRECRAWL_API_KEY"}
    try:
        url = "https://api.firecrawl.dev/v1/search"
        headers = {"Authorization": f"Bearer {FIRECRAWL_API_KEY}", "Content-Type": "application/json"}
        payload = {"query": query, "limit": 10}
        resp = requests.post(url, headers=headers, json=payload, timeout=25)
        return resp.json()
    except Exception as e:
        return {"error": str(e)}

print(f"[*] Iniciando varredura OSINT para {len(QUERIES)} variações...")

for q in QUERIES:
    print(f"\n--- Processando: {q} ---")

    # Serper
    print("  -> Consultando Serper.dev...")
    s_res = run_serper(q)
    RESULTS["serper"][q] = s_res
    time.sleep(0.5)

    # Tavily
    print("  -> Consultando Tavily...")
    t_res = run_tavily(q)
    RESULTS["tavily"][q] = t_res
    time.sleep(0.5)

    # Exa
    print("  -> Consultando Exa.ai...")
    e_res = run_exa(q)
    RESULTS["exa"][q] = e_res
    time.sleep(0.5)

# Firecrawl para os termos mais amplos
print("\n--- Consultando Firecrawl para termos principais ---")
for main_q in ['"Marcio Krefta Fontella"', '"Marcio Krefta"', 'kreftamarcio']:
    print(f"  -> Firecrawl: {main_q}...")
    f_res = run_firecrawl(main_q)
    RESULTS["firecrawl"][main_q] = f_res
    time.sleep(1)

out_file = os.path.join(SCRATCH_DIR, "osint_raw_results.json")
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)

print(f"\n[+] Varredura concluída! Dados brutos salvos em: {out_file}")
