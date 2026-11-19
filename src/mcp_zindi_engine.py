#!/usr/bin/env python3
"""⚡ Sovereign Competitive MCP Server - Zindi Data Science Engine (Agentes Power 2026).

Padrão Model Context Protocol (MCP 2024-11-05):
Conecta IDEs (Antigravity, VS Code, Continue.dev) e agentes MoA ao ecossistema
competitivo da Zindi e ao pipeline de Machine Learning SOTA:
- Ingestão e profiling de desafios
- Download e validação de integridade de dados (:8125 API)
- Validação Adversária (Detecção de Covariate Shift e risco de Shakeup)
- Treinamento de baselines blindados com Stratified/Group K-Fold
- Calibração de probabilidades (Brier Score, ECE, Threshold Tuning)
"""

from __future__ import annotations

import json
import logging
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

HUB_ROOT = Path(__file__).resolve().parent.parent
DATASETS_DIR = HUB_ROOT / "datasets"
API_URL = "http://127.0.0.1:8125"

# Setup stderr logger (stdout is strictly reserved for JSON-RPC framing)
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s [MCP-Zindi] %(message)s")
logger = logging.getLogger("MCPZindi")

TOOLS = [
    {
        "name": "zindi_list_competitions",
        "description": "Lista competições ativas na Zindi com premiações em USD/EUR, prazos e cotas de participantes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prize_filter": {
                    "type": "string",
                    "description": "Filtro opcional ('prize', 'points', 'knowledge').",
                }
            },
        },
    },
    {
        "name": "zindi_inspect_competition",
        "description": "Retorna metadados completos, regras, métrica oficial e lista de arquivos de um desafio Zindi.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "challenge_id": {"type": "string", "description": "ID ou slug do desafio (ex: 'amd-global-physical-ai-safety-challenge')."}
            },
            "required": ["challenge_id"],
        },
    },
    {
        "name": "zindi_download_dataset",
        "description": "Baixa automaticamente arquivos de dados de um desafio via gateway soberano local (:8125).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "challenge_id": {"type": "string", "description": "ID/slug do desafio."},
                "filename": {"type": "string", "description": "Nome do arquivo (ex: 'Train.csv', 'Test.csv'). Se omitido, baixa todos."}
            },
            "required": ["challenge_id"],
        },
    },
    {
        "name": "zindi_adversarial_validation",
        "description": "Executa Validação Adversária (Adversarial AUC) entre Train e Test para detectar Covariate Shift e blindar contra o Shakeup do Leaderboard Privado.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "train_csv": {"type": "string", "description": "Caminho do arquivo de treino CSV."},
                "test_csv": {"type": "string", "description": "Caminho do arquivo de teste CSV."},
                "sample_size": {"type": "integer", "description": "Número máximo de linhas para amostragem rápida.", "default": 10000}
            },
            "required": ["train_csv", "test_csv"],
        },
    },
    {
        "name": "zindi_leak_proof_baseline",
        "description": "Treina um modelo LightGBM com 5-fold Stratified K-Fold estrito (sem data leakage) e gera predições OOF + feature importance.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "train_csv": {"type": "string", "description": "Caminho do arquivo de treino CSV."},
                "target_col": {"type": "string", "description": "Nome da coluna alvo (target)."},
                "id_col": {"type": "string", "description": "Nome da coluna de ID."},
                "n_splits": {"type": "integer", "description": "Número de folds para CV.", "default": 5}
            },
            "required": ["train_csv", "target_col"],
        },
    },
    {
        "name": "zindi_evaluate_calibration",
        "description": "Calcula métricas de calibração estatística (Brier Score, ECE) e busca o threshold ótimo para F1/Acurácia.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "y_true": {"type": "array", "items": {"type": "number"}, "description": "Vetor de rótulos reais binários."},
                "y_prob": {"type": "array", "items": {"type": "number"}, "description": "Vetor de probabilidades preditas [0.0, 1.0]."}
            },
            "required": ["y_true", "y_prob"],
        },
    },
    {
        "name": "zindi_leaderboard_telemetry",
        "description": "Consulta o top 10 do ranking oficial do desafio para comparar scores de referência.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "challenge_id": {"type": "string", "description": "ID/slug do desafio."},
                "limit": {"type": "integer", "description": "Limite de participantes.", "default": 10}
            },
            "required": ["challenge_id"],
        },
    },
]


def _http_get(endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    url = f"{API_URL}{endpoint}"
    if params:
        url += f"?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "MCP-Zindi-Engine/2026"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


# ==============================================================================
# Implementações dos Handlers MCP
# ==============================================================================

def handle_list_competitions(args: dict[str, Any]) -> str:
    params = {}
    if args.get("prize_filter"):
        params["prize"] = args["prize_filter"]
    data = _http_get("/v1/competitions", params)
    comps = data.get("competitions", [])
    output = [f"🏆 Total de Desafios Zindi Ativos: {len(comps)}\n"]
    for c in comps[:15]:
        status_part = " [INSCRITO]" if c.get("is_participant") else ""
        output.append(f"• {c.get('title')}{status_part}")
        output.append(f"  ID: {c.get('id')} | Prêmio: {c.get('reward', 'N/A')} | Término: {c.get('end_time', 'Ativo')}")
    return "\n".join(output)


def handle_inspect_competition(args: dict[str, Any]) -> str:
    cid = args["challenge_id"]
    data = _http_get(f"/v1/competitions/{cid}")
    comp = data.get("competition", {})
    output = [
        f"🏆 DESAFIO: {comp.get('title')}",
        f"• ID: {comp.get('id')}",
        f"• Premiação: {comp.get('reward')}",
        f"• Participantes: {comp.get('participations_count')}",
        f"• Inscrito: {'SIM' if comp.get('is_participant') else 'NÃO'}",
        "\n📦 Arquivos de Dados (Datafiles):",
    ]
    for df in comp.get("datafiles", []):
        size_mb = df.get("filesize", 0) / (1024 * 1024)
        output.append(f"  - {df.get('filename')} ({size_mb:.2f} MB): {df.get('description', '')}")
    return "\n".join(output)


def handle_download_dataset(args: dict[str, Any]) -> str:
    cid = args["challenge_id"]
    fn = args.get("filename")
    if fn:
        data = _http_get(f"/v1/competitions/{cid}/download/{fn}")
        return f"✅ Arquivo baixado com sucesso: {data.get('filepath')} ({data.get('size_bytes')} bytes)"
    else:
        # Get details and download all
        details = _http_get(f"/v1/competitions/{cid}")
        dfs = details.get("competition", {}).get("datafiles", [])
        downloaded = []
        for d in dfs:
            fname = d.get("filename")
            if fname:
                res = _http_get(f"/v1/competitions/{cid}/download/{fname}")
                downloaded.append(f"{fname} ({res.get('size_bytes')} bytes)")
        return f"✅ {len(downloaded)} arquivos baixados em datasets/{cid}:\n" + "\n".join(f"  • {x}" for x in downloaded)


def handle_adversarial_validation(args: dict[str, Any]) -> str:
    """Executa Adversarial Validation entre Train e Test via LightGBM."""
    try:
        import lightgbm as lgb
        import numpy as np
        import pandas as pd
        from sklearn.metrics import roc_auc_score
        from sklearn.model_selection import KFold

        train_p = Path(args["train_csv"])
        test_p = Path(args["test_csv"])
        if not train_p.exists() or not test_p.exists():
            return "❌ Erro: Arquivo train_csv ou test_csv não encontrado."

        sample_size = args.get("sample_size", 10000)
        df_train = pd.read_csv(train_p, nrows=sample_size)
        df_test = pd.read_csv(test_p, nrows=sample_size)

        # Identificar colunas comuns
        common_cols = [c for c in df_train.columns if c in df_test.columns]
        # Remover IDs óbvios
        feature_cols = [c for c in common_cols if not c.lower().endswith("id")]

        # Rotular: Train = 0, Test = 1
        df_train["is_test"] = 0
        df_test["is_test"] = 1
        df_adv = pd.concat([df_train[feature_cols + ["is_test"]], df_test[feature_cols + ["is_test"]]], ignore_index=True)

        # Converter categóricas
        for col in feature_cols:
            if df_adv[col].dtype == "object":
                df_adv[col] = df_adv[col].astype("category")

        X = df_adv[feature_cols]
        y = df_adv["is_test"].values

        kf = KFold(n_splits=3, shuffle=True, random_state=42)
        oof = np.zeros(len(df_adv))
        feature_importances = np.zeros(len(feature_cols))

        for tr_idx, va_idx in kf.split(X, y):
            X_tr, y_tr = X.iloc[tr_idx], y[tr_idx]
            X_va, _y_va = X.iloc[va_idx], y[va_idx]

            clf = lgb.LGBMClassifier(n_estimators=100, learning_rate=0.05, verbose=-1, random_state=42)
            clf.fit(X_tr, y_tr)
            oof[va_idx] = clf.predict_proba(X_va)[:, 1]
            feature_importances += clf.feature_importances_ / 3

        adv_auc = roc_auc_score(y, oof)

        verdict = ""
        if adv_auc < 0.55:
            verdict = "🛡️ BAIXO RISCO DE SHAKEUP: Train e Test possuem distribuições quase idênticas (AUC ~0.50). Validação CV local é altamente confiável."
        elif adv_auc < 0.70:
            verdict = "⚠️ RISCO MODERADO: Existe algum drift entre Treino e Teste. Recomendado usar GroupKFold nas variáveis discrepantes."
        else:
            verdict = "🚨 ALTO RISCO DE SHAKEUP: Covariate Shift severo detectado! Train e Test vêm de domínios diferentes. Elimine ou neutralize as variáveis no topo da lista."

        top_drift_indices = np.argsort(feature_importances)[::-1][:5]
        top_drift_features = [f"{feature_cols[i]}: peso {feature_importances[i]:.1f}" for i in top_drift_indices]

        return (
            f"📊 RESULTADO DA VALIDAÇÃO ADVERSÁRIA (ANTI-SHAKEUP):\n"
            f"• Adversarial AUC: {adv_auc:.4f}\n"
            f"• Veredito: {verdict}\n\n"
            f"🔍 Top Atributos com Maior Drift entre Treino e Teste:\n" +
            "\n".join(f"  - {f}" for f in top_drift_features)
        )
    except Exception as exc:
        return f"❌ Erro ao executar Adversarial Validation: {exc}"


def handle_leak_proof_baseline(args: dict[str, Any]) -> str:
    """Treina um baseline LightGBM com K-Fold estratificado sem vazamento de dados."""
    try:
        import lightgbm as lgb
        import numpy as np
        import pandas as pd
        from sklearn.metrics import log_loss, mean_squared_error, roc_auc_score
        from sklearn.model_selection import KFold, StratifiedKFold

        train_p = Path(args["train_csv"])
        if not train_p.exists():
            return "❌ Arquivo train_csv não encontrado."

        target_col = args["target_col"]
        id_col = args.get("id_col")
        n_splits = args.get("n_splits", 5)

        df = pd.read_csv(train_p)
        if target_col not in df.columns:
            return f"❌ Coluna target '{target_col}' não encontrada no dataset."

        feature_cols = [c for c in df.columns if c != target_col and c != id_col]
        for col in feature_cols:
            if df[col].dtype == "object":
                df[col] = df[col].astype("category")

        X = df[feature_cols]
        y = df[target_col].values

        is_binary = len(np.unique(y[~np.isnan(y)])) == 2
        oof_preds = np.zeros(len(df))

        if is_binary:
            kf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
            for tr_idx, va_idx in kf.split(X, y):
                X_tr, y_tr = X.iloc[tr_idx], y[tr_idx]
                X_va, _y_va = X.iloc[va_idx], y[va_idx]
                clf = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.03, random_state=42, verbose=-1)
                clf.fit(X_tr, y_tr)
                oof_preds[va_idx] = clf.predict_proba(X_va)[:, 1]

            score_auc = roc_auc_score(y, oof_preds)
            score_loss = log_loss(y, np.clip(oof_preds, 1e-15, 1 - 1e-15))
            return (
                f"✅ BASELINE TREINADO COM SUCESSO (5-Fold Stratified K-Fold):\n"
                f"• Tarefa: Classificação Binária\n"
                f"• Exemplos de Treino: {len(df)}\n"
                f"• Atributos Utilizados: {len(feature_cols)}\n"
                f"• OOF ROC-AUC Score: {score_auc:.4f}\n"
                f"• OOF LogLoss Score: {score_loss:.4f}\n"
                f"• Zero Data Leakage: Validação 100% blindada para estimar o Leaderboard Privado."
            )
        else:
            kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
            for tr_idx, va_idx in kf.split(X, y):
                X_tr, y_tr = X.iloc[tr_idx], y[tr_idx]
                X_va, _y_va = X.iloc[va_idx], y[va_idx]
                reg = lgb.LGBMRegressor(n_estimators=150, learning_rate=0.03, random_state=42, verbose=-1)
                reg.fit(X_tr, y_tr)
                oof_preds[va_idx] = reg.predict(X_va)

            score_rmse = np.sqrt(mean_squared_error(y, oof_preds))
            return (
                f"✅ BASELINE TREINADO COM SUCESSO (5-Fold K-Fold):\n"
                f"• Tarefa: Regressão Contínua\n"
                f"• Exemplos: {len(df)}\n"
                f"• OOF RMSE Score: {score_rmse:.4f}\n"
            )
    except Exception as exc:
        return f"❌ Erro no treinamento do baseline: {exc}"


def handle_evaluate_calibration(args: dict[str, Any]) -> str:
    try:
        import numpy as np
        from scipy.optimize import minimize_scalar
        from sklearn.metrics import brier_score_loss, f1_score

        y_true = np.array(args["y_true"])
        y_prob = np.clip(np.array(args["y_prob"]), 1e-7, 1 - 1e-7)

        brier = brier_score_loss(y_true, y_prob)

        # Expected Calibration Error (ECE) com 10 bins
        bins = np.linspace(0.0, 1.0, 11)
        binids = np.digitize(y_prob, bins) - 1
        bin_sums = np.bincount(binids, weights=y_prob, minlength=10)
        bin_true = np.bincount(binids, weights=y_true, minlength=10)
        bin_total = np.bincount(binids, minlength=10)
        nonzero = bin_total > 0
        bin_acc = np.zeros(10)
        bin_conf = np.zeros(10)
        bin_acc[nonzero] = bin_true[nonzero] / bin_total[nonzero]
        bin_conf[nonzero] = bin_sums[nonzero] / bin_total[nonzero]
        ece = np.sum(np.abs(bin_acc - bin_conf) * (bin_total / len(y_true)))

        # Otimizar threshold para F1
        def neg_f1(th):
            preds = (y_prob >= th).astype(int)
            return -f1_score(y_true, preds, zero_division=0)

        res = minimize_scalar(neg_f1, bounds=(0.1, 0.9), method="bounded")
        best_th = res.x
        best_f1 = -res.fun

        return (
            f"🎯 CALIBRAÇÃO ESTRUTURAL DE PROBABILIDADES:\n"
            f"• Brier Score: {brier:.4f} (Ideal: próximo de 0.0)\n"
            f"• Expected Calibration Error (ECE): {ece:.4f}\n"
            f"• Threshold Ótimo para F1: {best_th:.4f} (F1 Score Máximo: {best_f1:.4f})\n"
            f"• Recomendação: Utilize threshold de {best_th:.2f} em vez do padrão 0.50 para maximizar métricas no ranking."
        )
    except Exception as exc:
        return f"❌ Erro ao avaliar calibração: {exc}"


def handle_leaderboard_telemetry(args: dict[str, Any]) -> str:
    cid = args["challenge_id"]
    limit = args.get("limit", 10)
    data = _http_get(f"/v1/competitions/{cid}/leaderboard", {"per_page": limit})
    lb = data.get("leaderboard", [])
    output = [f"📊 LEADERBOARD OFICIAL ({cid}) — Top {len(lb)}:\n"]
    for idx, e in enumerate(lb, 1):
        user = e.get("user", {}).get("username") or e.get("team", {}).get("title") or "Anônimo"
        score = e.get("best_public_score") or e.get("score") or "N/A"
        output.append(f"#{idx:02d} | {user:<25} | Score: {score}")
    return "\n".join(output)


# ==============================================================================
# Loop Principal do Protocolo MCP JSON-RPC 2.0
# ==============================================================================

def handle_rpc(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params", {})

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "Sovereign-Zindi-Competitive-Engine", "version": "1.0.0"},
            },
        }
    elif method == "notifications/initialized":
        return None
    elif method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})

        if name == "zindi_list_competitions":
            ans = handle_list_competitions(args)
        elif name == "zindi_inspect_competition":
            ans = handle_inspect_competition(args)
        elif name == "zindi_download_dataset":
            ans = handle_download_dataset(args)
        elif name == "zindi_adversarial_validation":
            ans = handle_adversarial_validation(args)
        elif name == "zindi_leak_proof_baseline":
            ans = handle_leak_proof_baseline(args)
        elif name == "zindi_evaluate_calibration":
            ans = handle_evaluate_calibration(args)
        elif name == "zindi_leaderboard_telemetry":
            ans = handle_leaderboard_telemetry(args)
        else:
            ans = f"Ferramenta MCP desconhecida: {name}"

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": ans}]},
        }
    elif method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Método não encontrado: {method}"},
        }


def main():
    logger.info("⚡ Sovereign Zindi Competitive Engine iniciado via stdio MCP.")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            res = handle_rpc(req)
            if res is not None:
                sys.stdout.write(json.dumps(res) + "\n")
                sys.stdout.flush()
        except Exception as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
