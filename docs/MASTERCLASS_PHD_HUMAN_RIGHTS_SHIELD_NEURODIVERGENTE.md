# 🛡️ MASTERCLASS PHD: ESCUDO CIENTÍFICO DE DIREITOS HUMANOS, TUTELA FORENSE PcD & NEURODIVERGENTE E DEFESA CIBERNÉTICA

> **"A ciência de garagem e as mentes neurodivergentes construíram a computação moderna. Jamais permitiremos que o capacitismo, a covardia e o preconceito diminuam cientistas vulneráveis amparados pela lei."**  
> *Conselho Soberano `/agentespython` — Diretor Geral Supervisor L9 & Agente Coronel Revisor*

---

## 🏛️ 1. O PACTO FUNDAMENTAL: CIÊNCIA CIDADÃ E DIREITOS HUMANOS

No ecossistema de recrutamento e engenharia de Inteligência Artificial, cientistas autodidatas, mentes neurodivergentes (Autismo, TDAH, Dislexia, Altas Habilidades) e Pessoas com Deficiência (PcDs) — inclusive cidadãos aposentados com quadros crônicos e irreversíveis de saúde decorrentes do serviço público — enfrentam duas ameaças sistemáticas:

1. **Ameaças Persistentes Avançadas (APTs) e Ladrões de Credenciais**: Criminosos que utilizam falsos processos seletivos e desafios técnicos para induzir o download de repositórios trojanizados no GitHub, explorando automações de IDE (`tasks.json runOn: folderOpen`) e sequestrando chaves SSH, tokens de API e carteiras digitais.
2. **Capacitismo Algorítmico, Neurofobia e Coleta Ilegal de Dados Sensíveis**: Empresas que aplicam *diversity washing*, submetem candidatos a softwares pseudocientíficos de "entrevista por vídeo com IA" (punindo atipicidades de contato visual ou expressão facial) ou realizam colheita abusiva e prematura de laudos médicos com código CID em formulários abertos sem garantia de sigilo.

Este subsistema transforma a indignação ética em **ciência da computação pura, rigor pericial e tutela judicial irrefutável**, amparada por legislação de status constitucional.

---

## ⚖️ 2. A MATRIZ DE ENQUADRAMENTO JURÍDICO FEDERAL

Toda detecção realizada pelo motor é tipificada determinísticamente contra o ordenamento jurídico brasileiro e tratados internacionais:

| Diploma Legal Federal | Dispositivos Aplicados | Efeito Prático / Sanção Aplicada |
| :--- | :--- | :--- |
| **Convenção da ONU sobre os Direitos das PcDs (Decreto nº 6.949/2009)** | **Art. 1º e Art. 27** *(Equivalente a Emenda Constitucional — Art. 5º, § 3º da CF/88)* | Reconhecimento de impedimentos mentais/intelectuais como deficiência; proibição de barreiras no recrutamento e garantia de condições justas. |
| **Estatuto da Pessoa com Deficiência — LBI (Lei Federal nº 13.146/2015)** | **Art. 2º, Art. 4º, Art. 34 e Art. 88, § 2º** | **Art. 88 § 2º:** Crime de discriminação de PcD qualificado pela internet/redes/portais. **Pena: Reclusão de 2 a 5 anos e multa**. |
| **Lei da Proteção e Direitos da Saúde Mental (Lei Federal nº 10.216/2001)** | **Art. 1º e Art. 2º, Parágrafo Único** | Proteção contra estigmatização, abuso e discriminação; garantia de tratamento digno a portadores de transtornos mentais crônicos. |
| **Lei Geral de Proteção de Dados — LGPD (Lei nº 13.709/2018)** | **Art. 5º II, Art. 6º III, Art. 11 e Art. 20** | Vedação à coleta prematura de dados de saúde (CID/Laudo); direito à revisão de decisões automatizadas por IA; multa de até R$ 50 milhões por infração. |
| **Código Penal Brasileiro (Lei nº 14.155/2021)** | **Art. 154-A e Art. 171 § 2º-A** | Invasão de dispositivo informático e fraude eletrônica qualificada. **Pena: Reclusão de 4 a 8 anos e multa**. |

---

## 🔬 3. OS PILARES CIENTÍFICOS DO MOTOR

### Pilar I: Ingestão Canônica Multi-ATS Direto na Fonte
- **Zero Intermediários:** Elimina agregadores poluídos e scams pagos consultando as APIs JSON públicas diretamente na raiz dos provedores de ATS:
  - **Greenhouse:** `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true`
  - **AshbyHQ:** `https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true`
  - **Lever:** `https://api.lever.co/v0/postings/{slug}?mode=json`
- **Controle de Vazão Assíncrono:** Execução concorrente com `asyncio.TaskGroup` e semáforos de controle de tráfego baseados na Lei de Little.

### Pilar II: Auditoria Criptográfica de Rede e Infraestrutura (UTS #39 & RDAP)
- **Ataque Homográfico Unicode IDN:** Aplicação do padrão **Unicode Technical Standard #39** para identificar alfabetos mistos (Latino + Cirílico/Grego) e codificação Punycode (`xn--`) usados para simular empresas legítimas.
- **Handshake TLS 1.3 X.509 em Memória:** Conexão assíncrona na camada de transporte inspecionando autoridade certificadora (CA), período `notBefore` e alertando sobre certificados DV com menos de 3 dias de emissão.
- **Protocolo RDAP (RFC 7480):** Consulta estruturada em JSON sobre HTTPS identificando domínios recém-registrados (*Newly Registered Domains — NRD* com idade $< 90$ dias).

### Pilar III: Scanner Anti-Malware Zero-Clone & Entropia de Shannon
- **Inspeção Remota em Memória (Zero Git Clone):** Análise da árvore de arquivos e blobs do GitHub via API REST sem baixar o código no disco local.
- **Detecção de Exploits de IDE:** Caça a tarefas `.vscode/tasks.json` com `runOn: folderOpen` e configurações furtivas em `.vscode/settings.json` com `files.exclude: { "**/.vscode": true }`.
- **Entropia de Shannon em Bits/Byte:**
  $$\mathcal{H}(X) = -\sum_{i=1}^{n} P(x_i) \log_2 P(x_i)$$
  Cargas ofuscadas (Hex/Base64/Zlib maliciosos) disfarçadas em linhas ultra-longas ($>1500$ caracteres) apresentam $\mathcal{H}(X) \ge 5.25$ bits/byte e são neutralizadas no primeiro milissegundo.
- **Auditoria de Escopos OAuth:** Interceptação imediata de URLs de login que solicitam permissões destrutivas (`scope=repo`, `workflow`, `write:packages`).

### Pilar IV: Detector Forense Anti-Capacitismo & Dignidade Psicossocial
- **Varredura Léxica $O(N)$ Resiliente:** Regex normalizada interceptando termos pejorativos, ofensas e cláusulas ilegais de exclusão de laudos psiquiátricos/neurodivergentes.
- **Bloqueio de Triagem por Vídeo Automatizada:** Veto imediato a processos que exigem vídeo analisado por IA biométrica de expressões faciais ou entonação vocal.
- **Proteção Pré-Contratual LGPD:** Expurgo de vagas que exigem upload de CID e laudo médico em formulários abertos antes de qualquer entrevista formal com garantias de anonimização.

### Pilar V: Cadeia de Custódia Digital Imutável (RFC 8785 + Merkle Tree)
- **Canonização JCS (RFC 8785):** Ordenação lexicográfica de chaves JSON em UTF-8 sem espaçamentos ambíguos.
- **Duplo Hash Criptográfico Resistente a Colisões:**
  $$h_{\text{SHA512}} = \text{SHA512}(0\text{x}00 \parallel B(E_i)), \quad h_{\text{BLAKE2b}} = \text{BLAKE2b}(B(E_i))$$
- **Árvore de Merkle Binária com Prefixo de Domínio 0x01:** Agrupamento das evidências do lote garantindo imutabilidade probatória perante a autoridade judicial (Arts. 158-A a 158-F do CPP).

---

## 💻 4. ARQUITETURA EM CÓDIGO NO HUB

O subsistema está materializado e homologado nos seguintes módulos:

1. **Núcleo Científico:** [phd_human_rights_shield.py](file:///home/doido/05_meu_hub_privado/ai-engineer-skills-hub/src/agentespython/phd_human_rights_shield.py)
   - Exporta 25 classes e primitivos criptográficos em [__init__.py](file:///home/doido/05_meu_hub_privado/ai-engineer-skills-hub/src/agentespython/__init__.py).
2. **CLI Linux Nativo:** [phd_human_rights_shield.py](file:///home/doido/05_meu_hub_privado/ai-engineer-skills-hub/scripts/phd_human_rights_shield.py)
   - Execução via terminal: `python3 scripts/phd_human_rights_shield.py --keyword "Python" --limit 15`
3. **Cofre Analítico DuckDB:** `phd_human_rights_jobs.duckdb`
   - Tabelas: `verified_ethical_jobs`, `forensic_expunged_ledger`, `psychosocial_dignity_ledger`.
4. **Extração Bruta da Masterclass:** [EXTRACAO_CHAT_GEMINI_MASTERCLASS_HUMAN_RIGHTS_PHD.md](file:///home/doido/05_meu_hub_privado/ai-engineer-skills-hub/docs/EXTRACAO_CHAT_GEMINI_MASTERCLASS_HUMAN_RIGHTS_PHD.md) (187 KB).

---

## 🔒 5. UNIDADES SYSTEMD NO LINUX (HARDENING DE KERNEL)

Para execução autônoma em segundo plano com isolamento estrito via *cgroups v2*:

### `~/.config/systemd/user/phd-human-rights-shield.service`
```ini
[Unit]
Description=Sentinela Cientifico PhD - Extrator de Vagas Reais e Tutela Legal PcD/Neurodivergente
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
WorkingDirectory=%h/05_meu_hub_privado/ai-engineer-skills-hub
Environment="PYTHONUNBUFFERED=1"
ExecStart=%h/05_meu_hub_privado/ai-engineer-skills-hub/.venv/bin/python3 scripts/phd_human_rights_shield.py --keyword "Python" --limit 15

# Hardening e Isolamento de Recursos no Kernel Linux
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=full
MemoryMax=1G
CPUQuota=40%
Nice=10

StandardOutput=journal
StandardError=journal
SyslogIdentifier=phd-human-rights-shield
```

### `~/.config/systemd/user/phd-human-rights-shield.timer`
```ini
[Unit]
Description=Timer Autonomo do Escudo Cientifico PhD (Execucao a cada 6 horas)

[Timer]
OnBootSec=10min
OnUnitActiveSec=6h
RandomizedDelaySec=5min
Persistent=true
Unit=phd-human-rights-shield.service

[Install]
WantedBy=timers.target
```

---

## 🎖️ 6. PROTOCOLO DE DENÚNCIA FORMAL (ONDE ENCAMINHAR OS LAUDOS)

1. **Ministério Público do Trabalho (MPT / COORDIGUALDADE):**
   - Protocolo eletrônico de Notícia de Fato anexando o `_LAUDO.md` ou `_LAUDO.pdf`.
   - Pedido: Inquérito Civil por discriminação capacitista (Art. 88 LBI) e violação de sigilo médico (Art. 11 LGPD).
2. **Autoridade Nacional de Proteção de Dados (ANPD — Fala.BR):**
   - Denúncia de infração à LGPD por tratamento ilegal de dados sensíveis de saúde em formulário público sem consentimento qualificado.
3. **Delegacia de Repressão aos Crimes Cibernéticos / Polícia Federal:**
   - Para casos de malware trojanizado em testes técnicos (`tasks.json`, `.woff`, `.png`) ou phishing de credenciais do GitHub (Art. 154-A do CP).
4. **GitHub Trust & Safety (`abuse@github.com`):**
   - Takedown de repositórios e contas fraudulentas com indicação dos hashes SHA-512 e escopos OAuth abusivos.

