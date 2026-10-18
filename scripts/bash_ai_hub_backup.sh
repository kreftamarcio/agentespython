# ==============================================================================
# 🧙 GEMINI PRO ENGINE — ANTIGRAVITY BASH ENVIRONMENT
# Foco exclusivo: Google Gemini Pro + Antigravity IDE + GitHub Repos da Conversa
# ==============================================================================

# ══════════ CREDENCIAIS GOOGLE GEMINI (MODELO EXCLUSIVO) ══════════
export GEMINI_API_KEY="${GEMINI_API_KEY:-AQ.Ab8RN6JrjN3YtAWNLl3kzDYK4MIC9OqdAj10UNaZrF_nfwt1KA}"

# ══════════ FERRAMENTAS MCP ATIVAS ══════════
export FIRECRAWL_API_KEY="${FIRECRAWL_API_KEY:-fc-acdb54c8d8544af28eb2ec5040384617}"
export EXA_API_KEY="${EXA_API_KEY:-653acedf-64e4-4db3-a7d4-d9b493425f6a}"
export TAVILY_API_KEY="${TAVILY_API_KEY:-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}"
export HOSTINGER_API_TOKEN="${HOSTINGER_API_TOKEN:-Boffx9M8eiQbGDuMe1D9aibhfC7NeXrRuG8O1nfS3f609b17}"

# ══════════ WORKSPACE & DIRETÓRIOS ══════════
export AI_WORKSPACE="/home/doido/ai-skills-workspace"
export AI_HUB="$AI_WORKSPACE/05_meu_hub_privado/ai-engineer-skills-hub"
export AI_SCRIPTS="$AI_HUB/scripts"
export AI_SKILLS="$AI_HUB/skills"
export AI_PROMPTS="$AI_HUB/prompts"

# ══════════ PERFORMANCE DE RUNTIME ══════════
export NODE_COMPILE_CACHE=/tmp/v8-compile-cache
export PYTHONPYCACHEPREFIX=/tmp/pycache
export PYTHONDONTWRITEBYTECODE=1

# ══════════ ALIASES DE NAVEGAÇÃO ══════════
alias ws='cd $AI_WORKSPACE'
alias hub='cd $AI_HUB'
alias sk='cd $AI_SKILLS'
alias pr='cd $AI_PROMPTS'
alias scripts='cd $AI_SCRIPTS'

# Repositórios de referência locais (somente leitura)
alias cookbooks='cd $AI_WORKSPACE/01_cookbooks_oficiais'
alias ref-skills='cd $AI_WORKSPACE/02_agent_skills_e_harnesses'
alias ref-prompts='cd $AI_WORKSPACE/03_prompts_e_ferramentas'
alias evals='cd $AI_WORKSPACE/06_compiladores_e_evals'
alias trending='cd $AI_WORKSPACE/07_top_trending_hoje'
alias audit='cd $AI_WORKSPACE/08_auditoria_e_sistema'

# ══════════ SCRAPERS DE TOKENS E SKILLS ══════════
alias scrape='ai-repo-scraper'
alias scrape-repo='ai-repo-scraper'
alias scrape-skill='ai-repo-scraper --as-skill'
alias scrape-prompt='ai-repo-scraper --as-prompt'
alias harvest-skills='gemini-skills-scraper'

# ══════════ CATÁLOGO GLOBAL DE REPOSITÓRIOS DA CONVERSA ══════════
alias repos-all='repo-catalog'
alias repos-gemini='repo-catalog --category google'
alias repos-antigravity='repo-catalog --category antigravity'
alias repos-prompts='repo-catalog --category prompts'
alias repos-agents='repo-catalog --category agents'
alias repos-evals='repo-catalog --category compiladores'

# Scrape direto por atalho do catálogo
repo-scrape() {
    local target="$1"
    if [ -z "$target" ]; then
        echo "Uso: repo-scrape <atalho-ou-owner/repo>"
        echo "Exemplo: repo-scrape gemini-cookbook  ou  repo-scrape langgpt"
        return 1
    fi
    local full_repo=$(repo-catalog --resolve "$target")
    echo -e "\033[1;32m🧙 Scraping repositório: $full_repo\033[0m"
    ai-repo-scraper "$full_repo" --as-skill
}

# Clonar repo de referência direto do catálogo
repo-clone() {
    local target="$1"
    local group="${2:-07_top_trending_hoje}"
    if [ -z "$target" ]; then
        echo "Uso: repo-clone <atalho-ou-owner/repo> [grupo]"
        return 1
    fi
    local full_repo=$(repo-catalog --resolve "$target")
    local repo_name=$(echo "$full_repo" | cut -d'/' -f2)
    local dest="$AI_WORKSPACE/$group/$repo_name"
    echo -e "\033[1;36m📦 Clonando $full_repo (shallow) → $dest\033[0m"
    git clone --depth 1 "https://github.com/$full_repo.git" "$dest"
}

# Ver repo no GitHub
repo-view() {
    local target="$1"
    if [ -z "$target" ]; then
        echo "Uso: repo-view <atalho-ou-owner/repo>"
        return 1
    fi
    local full_repo=$(repo-catalog --resolve "$target")
    gh repo view "$full_repo" --web 2>/dev/null || gh repo view "$full_repo"
}

# ══════════ ATALHOS DIRETOS DE SCRAPING DE TOP REPOS ══════════
alias scrape-gemini-cookbook='ai-repo-scraper google-gemini/cookbook --as-skill'
alias scrape-gemini-skills='gemini-skills-scraper --repo google-gemini/gemini-skills'
alias scrape-stitch-skills='gemini-skills-scraper --repo google-labs-code/stitch-skills'
alias scrape-gcp-genai='ai-repo-scraper GoogleCloudPlatform/generative-ai --as-skill'
alias scrape-antigravity-vault='gemini-skills-scraper --repo rmyndharis/antigravity-skills'
alias scrape-conductor='gemini-skills-scraper --repo gemini-cli-extensions/conductor'
alias scrape-artemis='ai-repo-scraper google/artemis --as-skill'
alias scrape-langgpt='ai-repo-scraper langgptai/LangGPT --as-skill'
alias scrape-prompt-guide='ai-repo-scraper dair-ai/Prompt-Engineering-Guide --as-skill'
alias scrape-promptfoo='ai-repo-scraper promptfoo/promptfoo --as-skill'
alias scrape-system-prompts='ai-repo-scraper asgeirtj/system_prompts_leaks --as-prompt'
alias scrape-dspy='ai-repo-scraper stanfordnlp/dspy --as-skill'
alias scrape-codegraph='ai-repo-scraper colbymchenry/codegraph --as-skill'
alias scrape-n8n-skills='gemini-skills-scraper --repo WilkoMarketing/antigravity-n8n-skills'
alias scrape-hero-landing='gemini-skills-scraper --repo nroadley/Creating-Oneshot-Hero-Landing-Pages'

# ══════════ GIT HUB SYNC & CONTROLE DE VERSÃO ══════════
alias gs='git status -sb'
alias gl='git log --graph --oneline --decorate -n 10'
alias gp='git push'
alias ga='git add -A'
alias gc='git commit -m'
alias gac='git add -A && git commit -m'

alias repos='gh repo list --limit 25'
alias stars='gh api user/starred --paginate -q ".[].full_name" | head -n 30'

hub-pull() {
    (cd "$AI_HUB" && git pull --rebase)
}

hub-push() {
    local msg="${1:-update hub}"
    (cd "$AI_HUB" && git add -A && git commit -m "$msg" && git push)
}

hub-sync() {
    hub-pull && hub-push "${1:-sync skills and prompts}"
}

# ══════════ BUSCADORES DE REPOS DE PROMPT ENGINEERING ══════════

gh-search-ai() {
    local query="${1:-prompt engineering}"
    echo -e "\033[1;32m🔍 Buscando repos de IA no GitHub: '$query'\033[0m"
    gh search repos "$query" \
        --sort stars \
        --order desc \
        --limit 15 \
        --json fullName,stargazersCount,description \
        --template '{{range .}}⭐ {{.stargazersCount | printf "%-6.0f"}} {{.fullName}}
   {{.description}}
{{end}}'
}

gh-search-prompts() {
    local query="${1:-prompt engineering}"
    echo -e "\033[1;35m📝 Buscando repositórios de Prompts no GitHub: '$query'\033[0m"
    gh search repos "$query in:name,description,topics" \
        --sort stars \
        --order desc \
        --limit 15 \
        --json fullName,stargazersCount,description \
        --template '{{range .}}⭐ {{.stargazersCount | printf "%-6.0f"}} \033[1;36m{{.fullName}}\033[0m
   {{.description}}
{{end}}'
}

gh-top-prompts() {
    echo -e "\033[1;33m🏆 Top Repositórios de Prompt Engineering no GitHub:\033[0m"
    gh search repos "prompt engineering topic:prompt-engineering" \
        --sort stars \
        --order desc \
        --limit 10 \
        --json fullName,stargazersCount,description \
        --template '{{range .}}⭐ {{.stargazersCount | printf "%-6.0f"}} \033[1;32m{{.fullName}}\033[0m
   {{.description}}
{{end}}'
}

# Listar todas as skills do hub
hub-skills() {
    echo -e "\033[1;32m🦸 Skills no Hub Privado:\033[0m"
    for d in "$AI_SKILLS"/*/; do
        if [ -f "$d/SKILL.md" ]; then
            local name=$(basename "$d")
            local desc=$(head -n 5 "$d/SKILL.md" | grep "description:" | sed 's/description: //')
            echo -e "  \033[1;36m$name\033[0m — $desc"
        fi
    done
}

# Listar todos os prompts do hub
hub-prompts() {
    echo -e "\033[1;35m📝 Prompts no Hub Privado:\033[0m"
    for d in "$AI_PROMPTS"/*/; do
        local name=$(basename "$d")
        echo -e "  \033[1;35m$name\033[0m"
    done
}

# Painel consolidado do ecossistema Gemini
hub-status() {
    echo -e "\033[1;32m"
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║        🧙 GEMINI PRO — AI ENGINEER SKILLS HUB          ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo -e "\033[0m"
    echo -e "\033[1;36m  Modelo:\033[0m Google Gemini Pro (contas AI Pro)"
    echo -e "\033[1;36m  IDE:\033[0m    Google Antigravity IDE"
    echo -e "\033[1;36m  Hub:\033[0m    $AI_HUB"
    echo ""
    echo -e "\033[1;33m  Skills Ativas:\033[0m $(find "$AI_SKILLS" -name "SKILL.md" 2>/dev/null | wc -l)"
    echo -e "\033[1;33m  Prompts Hub:\033[0m   $(ls -d "$AI_PROMPTS"/*/ 2>/dev/null | wc -l)"
    echo -e "\033[1;33m  Repos no Catálogo:\033[0m $(repo-catalog --json 2>/dev/null | grep -c '\"repo\":')"
    echo -e "\033[1;33m  Workspace:\033[0m     $(du -sh "$AI_WORKSPACE" 2>/dev/null | cut -f1)"
    echo ""
    echo -e "\033[1;32m  Catálogo de Repositórios da Conversa:\033[0m"
    echo "    repos-all              → Ver todos os 35+ repos curados da sessão"
    echo "    repos-gemini           → Repositórios oficiais Google Gemini"
    echo "    repos-antigravity      → Repositórios do ecossistema Antigravity IDE"
    echo "    repos-prompts          → Repositórios mundiais de Prompt Engineering"
    echo "    repos-agents           → Repositórios de Agent Harnesses e Compiladores"
    echo "    repo-scrape <atalho>   → Scrape de qualquer repo direto para o Hub"
    echo ""
    echo -e "\033[1;32m  Comandos Globais:\033[0m"
    echo "    gh-search-prompts 'q'  → Buscar novos repos de prompts no GitHub"
    echo "    gh-top-prompts         → Top repos de engenharia de prompt mundial"
    echo "    harvest-skills         → Varredura global via API autenticada"
    echo "    hub-sync               → Sincronizar hub com git remote"
}

# ══════════════════════════════════════════════════════════════════════════════
# 🏆 GITHUB DEVELOPER PROGRAM — PERKS & POWER TOOLS
# Conta: kreftamarcio | Plano: Pro | 2FA: ativo | Orgs: testttdev, tacoassessoria
# Rate Limit: 5,000 req/h (autenticado) | Repos: 22 públicos + 33 privados
# Scopes: FULL (admin:enterprise, admin:org, repo, codespace, workflow, copilot)
# ══════════════════════════════════════════════════════════════════════════════

# --- Identidade GitHub Developer ---
export GH_USER="kreftamarcio"
export GH_ORG_PERSONAL="tacoassessoria"
export GH_ORG_DEV="testttdev"
export GH_PLAN="pro"
export GH_RATE_LIMIT=5000

# --- GitHub Models API (Developer Program perk) ---
# Acesso a modelos de IA via GitHub Marketplace Models — inclui Gemini!
gh-models() {
    echo -e "\033[1;35m🤖 GitHub Models disponíveis (Developer Program):\033[0m"
    gh api /marketplace_listing/plans 2>/dev/null | head -20 || \
    echo "  Acesse: https://github.com/marketplace/models"
    echo ""
    echo -e "  \033[1;36mDica:\033[0m Use 'gh model run' quando disponível"
}

# --- Painel GitHub Developer Program ---
gh-dev-status() {
    echo -e "\033[1;35m"
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║     🏆 GITHUB DEVELOPER PROGRAM — STATUS PANEL         ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo -e "\033[0m"
    
    local rate_info=$(gh api rate_limit -q '.rate | "\(.remaining)/\(.limit)"' 2>/dev/null)
    local search_info=$(gh api rate_limit -q '.resources.search | "\(.remaining)/\(.limit)"' 2>/dev/null)
    local graphql_info=$(gh api rate_limit -q '.resources.graphql | "\(.remaining)/\(.limit)"' 2>/dev/null)
    
    echo -e "  \033[1;36mConta:\033[0m       $GH_USER"
    echo -e "  \033[1;36mPlano:\033[0m       $GH_PLAN (Developer Program)"
    echo -e "  \033[1;36m2FA:\033[0m         ✅ Ativo"
    echo -e "  \033[1;36mOrgs:\033[0m        $GH_ORG_PERSONAL, $GH_ORG_DEV"
    echo ""
    echo -e "  \033[1;33m📊 Rate Limits:\033[0m"
    echo -e "    REST API:    $rate_info req/h"
    echo -e "    Search API:  $search_info req/min"
    echo -e "    GraphQL:     $graphql_info req/h"
    echo ""
    
    local pub=$(gh api user -q '.public_repos' 2>/dev/null)
    local priv=$(gh api user -q '.total_private_repos' 2>/dev/null)
    local disk=$(gh api user -q '.disk_usage' 2>/dev/null)
    local disk_mb=$((disk / 1024))
    
    echo -e "  \033[1;33m📦 Repositórios:\033[0m"
    echo -e "    Públicos:    $pub"
    echo -e "    Privados:    $priv (ilimitados no Pro)"
    echo -e "    Disco:       ${disk_mb} MB"
    echo ""
    echo -e "  \033[1;32m🎁 Perks Ativos (Pro + Developer Program):\033[0m"
    echo "    ✅ Repos privados ilimitados"
    echo "    ✅ 3,000 min/mês GitHub Actions"
    echo "    ✅ 2 GB GitHub Packages storage"
    echo "    ✅ GitHub Pages em repos privados"
    echo "    ✅ Wikis em repos privados"
    echo "    ✅ Branch protection rules"
    echo "    ✅ Multiple reviewers em PRs"
    echo "    ✅ Draft PRs"
    echo "    ✅ Auto-merge"
    echo "    ✅ GitHub Codespaces"
    echo "    ✅ Required status checks"
    echo "    ✅ Dependabot security updates"
    echo "    ✅ GitHub Models marketplace"
    echo "    ✅ API Rate: 5,000 req/h (vs 60 anônimo)"
}

# --- Scraper Turbo com Rate Limit Otimizado (Pro) ---
gh-turbo-scrape() {
    local repo="$1"
    local branch="${2:-main}"
    if [ -z "$repo" ]; then
        echo "Uso: gh-turbo-scrape <owner/repo> [branch]"
        return 1
    fi
    
    echo -e "\033[1;32m⚡ Turbo Scrape (Pro 5k/h): $repo\033[0m"
    local rate_before=$(gh api rate_limit -q '.rate.remaining' 2>/dev/null)
    
    # Buscar tree recursiva + extrair skills em paralelo
    local tree=$(gh api "repos/$repo/git/trees/$branch?recursive=1" -q '.tree[] | select(.path | endswith("SKILL.md")) | .path' 2>/dev/null)
    local count=$(echo "$tree" | grep -c "SKILL.md" 2>/dev/null || echo 0)
    
    if [ "$count" -eq 0 ]; then
        echo -e "  \033[1;33m⚠ Nenhuma SKILL.md encontrada. Tentando busca genérica...\033[0m"
        tree=$(gh api "repos/$repo/git/trees/$branch?recursive=1" -q '.tree[] | select(.path | test("\\.(md|py|ts|js)$")) | select(.path | test("(skill|prompt|agent|recipe)"; "i")) | .path' 2>/dev/null)
        count=$(echo "$tree" | wc -l)
    fi
    
    local rate_after=$(gh api rate_limit -q '.rate.remaining' 2>/dev/null)
    local used=$((rate_before - rate_after))
    
    echo -e "  \033[1;36m📄 Arquivos encontrados:\033[0m $count"
    echo -e "  \033[1;36m🔑 API calls usadas:\033[0m $used (restam: $rate_after/$GH_RATE_LIMIT)"
    echo "$tree"
}

# --- Busca Avançada com GraphQL (Developer Program) ---
gh-graphql-search() {
    local query="${1:-gemini skills}"
    echo -e "\033[1;32m🔮 GraphQL Search (Developer Program): '$query'\033[0m"
    gh api graphql -f query="
    {
      search(query: \"$query\", type: REPOSITORY, first: 15) {
        repositoryCount
        nodes {
          ... on Repository {
            nameWithOwner
            stargazerCount
            description
            primaryLanguage { name }
            updatedAt
            repositoryTopics(first: 5) {
              nodes { topic { name } }
            }
          }
        }
      }
    }
    " --jq '.data.search | "Total: \(.repositoryCount) repos\n" + (.nodes[] | "⭐ \(.stargazerCount)\t\(.nameWithOwner)\t[\(.primaryLanguage.name // "N/A")]\n  \(.description // "Sem descrição")\n  Topics: \([.repositoryTopics.nodes[].topic.name] | join(", "))\n")'
}

# --- Fork & Contribute (Developer Program) ---
gh-fork-and-track() {
    local repo="$1"
    if [ -z "$repo" ]; then
        echo "Uso: gh-fork-and-track <owner/repo>"
        return 1
    fi
    echo -e "\033[1;32m🍴 Fork + Track (Developer Program): $repo\033[0m"
    gh repo fork "$repo" --clone=false --remote=true 2>/dev/null
    echo -e "  \033[1;36m✅ Fork criado em: $GH_USER/$(echo $repo | cut -d'/' -f2)\033[0m"
    echo -e "  \033[1;36m👁 Watching original para updates\033[0m"
    gh api "repos/$repo/subscription" -X PUT -f subscribed=true 2>/dev/null
}

# --- Webhook Intelligence (Developer Program) ---
gh-watch-repos() {
    echo -e "\033[1;35m👁 Repositórios que você está monitorando:\033[0m"
    gh api user/subscriptions --paginate -q '.[].full_name' 2>/dev/null | head -30
}

# --- Audit Log (Enterprise scope) ---
gh-audit() {
    echo -e "\033[1;33m📋 Audit Log recente:\033[0m"
    gh api "orgs/$GH_ORG_PERSONAL/audit-log?per_page=10" 2>/dev/null | \
        python3 -c "import sys,json; [print(f'  {e.get(\"@timestamp\",\"?\")} | {e.get(\"action\",\"?\")} | {e.get(\"actor\",\"?\")}') for e in json.load(sys.stdin)]" 2>/dev/null || \
        echo "  (Audit log não disponível para esta org)"
}

# --- Monitorar Rate Limit em tempo real ---
gh-rate() {
    echo -e "\033[1;36m📊 GitHub API Rate Limits (Pro Account):\033[0m"
    gh api rate_limit --jq '.resources | to_entries[] | "  \(.key): \(.value.remaining)/\(.value.limit) (reset: \(.value.reset | todate))"'
}

# --- Criar repo no hub ou org com defaults Pro ---
gh-create-pro() {
    local name="$1"
    local visibility="${2:-private}"
    local org="${3:-$GH_ORG_PERSONAL}"
    if [ -z "$name" ]; then
        echo "Uso: gh-create-pro <nome> [private|public] [org]"
        return 1
    fi
    echo -e "\033[1;32m🚀 Criando repo Pro: $org/$name ($visibility)\033[0m"
    gh repo create "$org/$name" \
        --"$visibility" \
        --description "Created via Gemini Antigravity Hub" \
        --enable-issues \
        --enable-wiki \
        --add-readme \
        --license MIT 2>/dev/null
    echo -e "  \033[1;36m✅ Repo criado: https://github.com/$org/$name\033[0m"
    # Habilitar branch protection (Pro perk)
    gh api "repos/$org/$name/branches/main/protection" \
        -X PUT \
        -f "required_status_checks[strict]=true" \
        -f "required_status_checks[contexts][]=" \
        -f "enforce_admins=false" \
        -f "required_pull_request_reviews[dismiss_stale_reviews]=true" \
        -f "required_pull_request_reviews[required_approving_review_count]=1" \
        -f "restrictions=null" 2>/dev/null && \
    echo -e "  \033[1;36m🔒 Branch protection ativado (Pro perk)\033[0m" || true
}

# --- Skills trending no GitHub agora ---
gh-trending-skills() {
    echo -e "\033[1;33m🔥 Repos de Skills/Agents trending no GitHub:\033[0m"
    gh search repos "gemini skills OR antigravity skills OR agent skills" \
        --sort updated \
        --order desc \
        --limit 15 \
        --json fullName,stargazersCount,description,updatedAt \
        --template '{{range .}}⭐ {{.stargazersCount | printf "%-6.0f"}} \033[1;32m{{.fullName}}\033[0m ({{.updatedAt | timeago}})
   {{.description}}
{{end}}'
}

# --- Bulk Star repos do catálogo ---
gh-star-catalog() {
    echo -e "\033[1;33m⭐ Starring todos os repos do catálogo...\033[0m"
    local repos=(
        "google-gemini/cookbook"
        "google-gemini/gemma-cookbook"
        "GoogleCloudPlatform/generative-ai"
        "langgptai/LangGPT"
        "dair-ai/Prompt-Engineering-Guide"
        "NirDiamant/Prompt_Engineering"
        "stanfordnlp/dspy"
        "promptfoo/promptfoo"
        "rmyndharis/antigravity-skills"
        "google-labs-code/stitch-skills"
    )
    for r in "${repos[@]}"; do
        gh api "user/starred/$r" -X PUT 2>/dev/null && \
            echo -e "  ⭐ \033[1;36m$r\033[0m" || \
            echo -e "  ⚠ \033[1;31m$r (erro)\033[0m"
    done
    echo -e "\033[1;32m✅ Catálogo starred!\033[0m"
}

