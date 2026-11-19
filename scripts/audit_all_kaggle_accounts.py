#!/usr/bin/env python3
import json
import subprocess
import requests
from pathlib import Path

accounts_dir = Path.home() / ".kaggle" / "accounts"
results = []

for acc_dir in sorted(accounts_dir.iterdir()):
    if not acc_dir.is_dir():
        continue
    k_file = acc_dir / "kaggle.json"
    tok_file = acc_dir / "access_token"
    if not k_file.exists():
        continue
    
    data = json.loads(k_file.read_text())
    uname = data["username"]
    key = data["key"]
    tok = tok_file.read_text().strip() if tok_file.exists() else None
    
    print("\n" + "=" * 60)
    print(f"🔍 AUDITORIA: Conta {uname}")
    print("=" * 60)
    
    # 1. Test CLI
    env = {
        "KAGGLE_USERNAME": uname,
        "KAGGLE_KEY": key,
        "PATH": "/home/doido/.local/bin:/usr/bin:/bin"
    }
    cmd = ["kaggle", "competitions", "list", "--page-size", "1"]
    res_cli = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=10)
    cli_ok = (res_cli.returncode == 0)
    if cli_ok:
        print("  • Kaggle CLI (competitions list): ✅ 200 OK (Autenticada)")
    else:
        print(f"  • Kaggle CLI: ❌ Erro: {res_cli.stderr.strip()[:60]}")
    
    # 2. Test GetModelProxyQuotas
    url_quota = "https://api.kaggle.com/v1/models.ModelProxyApiService/GetModelProxyQuotas"
    if tok:
        headers = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
        r_quota = requests.post(url_quota, headers=headers, json={}, timeout=10)
    else:
        r_quota = requests.post(url_quota, auth=(uname, key), json={}, timeout=10)
        
    quota_ok = (r_quota.status_code == 200)
    if quota_ok:
        q_balances = r_quota.json().get("quotaBalances", [])
        print(f"  • Quota Model Proxy ($10/dia): ✅ Ativa (200 OK) -> {q_balances}")
    else:
        print(f"  • Quota Model Proxy: ❌ Status {r_quota.status_code}")
        
    # 3. Test CreateDefaultModelProxyToken
    url_token = "https://api.kaggle.com/v1/models.ModelProxyApiService/CreateDefaultModelProxyToken"
    if tok:
        r_token = requests.post(url_token, headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, json={}, timeout=10)
    else:
        r_token = requests.post(url_token, auth=(uname, key), json={}, timeout=10)
        
    token_ok = (r_token.status_code == 200)
    if token_ok:
        t_data = r_token.json()
        print(f"  • Model Proxy Token: ✅ 200 OK (Token: {t_data.get('token')[:15]}...)")
    else:
        print(f"  • Model Proxy Token: ⚠️ Status {r_token.status_code}: {r_token.text[:80]}")
        
    results.append({
        "username": uname,
        "cli_ok": cli_ok,
        "quota_ok": quota_ok,
        "token_ok": token_ok
    })

print("\n" + "=" * 60)
print("📊 RESUMO GERAL DAS 4 CONTAS KAGGLE:")
print("=" * 60)
for r in results:
    status_str = "100% OPERACIONAL" if r["cli_ok"] and r["quota_ok"] else "PARCIAL"
    cli_str = "OK" if r["cli_ok"] else "ERR"
    quota_str = "OK ($10/dia)" if r["quota_ok"] else "ERR"
    print(f"  {r['username']:22} | CLI: {cli_str:3} | Quota: {quota_str:12} | Status: {status_str}")

