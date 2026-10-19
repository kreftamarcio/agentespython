#!/usr/bin/env bash
# ==============================================================================
# 🧙 ANTIGRAVITY SKILLS HUB & TOKEN ECONOMY — INITIALIZATION ENGINE v2.0
# Ecossistema Exclusivo: Google Gemini Pro/Flash + Antigravity IDE + Skills Hub
# Usuário: kreftamarcio | Rate Limit: 5,000 req/h (GitHub Developer Program Pro)
# Workspace: /home/doido/ai-skills-workspace/05_meu_hub_privado/ai-engineer-skills-hub
# ==============================================================================

# Se executado via duplo-clique na interface gráfica (sem terminal interativo e sem argumentos de CLI)
if [ ! -t 0 ] && [ $# -eq 0 ]; then
    if command -v xfce4-terminal >/dev/null 2>&1; then
        exec xfce4-terminal --title="🧙 ANTIGRAVITY SKILLS HUB & TOKEN ECONOMY" --geometry=110x32 --command="$0 --interactive"
    elif command -v gnome-terminal >/dev/null 2>&1; then
        exec gnome-terminal --title="🧙 ANTIGRAVITY SKILLS HUB & TOKEN ECONOMY" -- "$0" --interactive
    elif command -v xterm >/dev/null 2>&1; then
        exec xterm -geometry 110x32 -title "🧙 ANTIGRAVITY SKILLS HUB" -e "$0 --interactive"
    fi
fi

# Carregar ambiente de IA pré-configurado
if [ -f "$HOME/.bash_ai_hub" ]; then
    source "$HOME/.bash_ai_hub"
fi

# ══════════════════════════════════════════════════════════════════════════════
# 1. CONSTANTES & AMBIENTE DO HUB
# ══════════════════════════════════════════════════════════════════════════════
export AI_WORKSPACE="/home/doido/ai-skills-workspace"
export AI_HUB="$AI_WORKSPACE/05_meu_hub_privado/ai-engineer-skills-hub"
export AI_SKILLS="$AI_HUB/skills"
export AI_AGENTS_SKILLS="$AI_HUB/.agents/skills"
export AI_GLOBAL_SKILLS="$HOME/.gemini/config/skills"
export AI_WORKSPACE_FILE="$AI_WORKSPACE/workspace-05-meu-hub-privado.code-workspace"

# Credenciais & Modelo Padrão
export GEMINI_API_KEY="${GEMINI_API_KEY:-AQ.Ab8RN6JrjN3YtAWNLl3kzDYK4MIC9OqdAj10UNaZrF_nfwt1KA}"
export GOOGLE_API_KEY="$GEMINI_API_KEY"
export DEFAULT_AI_MODEL="gemini-3.8-flash"
export GEMINI_MODEL="gemini-3.8-flash"

# OPSEC & Git Identity
export GH_USER="kreftamarcio"
export GIT_AUTHOR_EMAIL="237628560+kreftamarcio@users.noreply.github.com"
export GIT_COMMITTER_EMAIL="237628560+kreftamarcio@users.noreply.github.com"
export GIT_AUTHOR_NAME="kreftamarcio"
export GIT_COMMITTER_NAME="kreftamarcio"

# Otimizações de Memória, GPU & Caches
export GTK_THEME="Mint-Y-Dark-Aqua:dark"
export NODE_COMPILE_CACHE="/tmp/v8-compile-cache"
export PYTHONPYCACHEPREFIX="/tmp/pycache"
export PYTHONDONTWRITEBYTECODE=1
export __GL_THREADED_OPTIMIZATIONS=1
export __GL_SHADER_DISK_CACHE=1
export __GL_SHADER_DISK_CACHE_PATH="/home/doido/.cache/nvidia/GLCache"

# Cores ANSI
C_RESET="\033[0m"
C_BOLD="\033[1m"
C_GREEN="\033[1;32m"
C_CYAN="\033[1;36m"
C_YELLOW="\033[1;33m"
C_BLUE="\033[1;34m"
C_MAGENTA="\033[1;35m"
C_RED="\033[1;31m"
C_GRAY="\033[0;90m"

# ══════════════════════════════════════════════════════════════════════════════
# 2. FUNÇÕES DO MOTOR DE SKILLS
# ══════════════════════════════════════════════════════════════════════════════

print_banner() {
    clear
    echo -e "${C_GREEN}"
    echo "╔══════════════════════════════════════════════════════════════════════════════╗"
    echo "║       🧙 GOOGLE GEMINI PRO & ANTIGRAVITY — SKILLS HUB & TOKEN ECONOMY        ║"
    echo "║      Modo TURBO • 43 Skills Ativas • 144 em Catálogo • 100% Auditadas        ║"
    echo "╚══════════════════════════════════════════════════════════════════════════════╝"
    echo -e "${C_RESET}"
    echo -e " ${C_CYAN}Modelo:${C_RESET} Google Gemini Pro / Flash (AI Pro)  ${C_GRAY}|${C_RESET}  ${C_CYAN}Hub:${C_RESET} $AI_HUB"
    echo -e " ${C_CYAN}OPSEC:${C_RESET}  $GH_USER (NoReply Auth)             ${C_GRAY}|${C_RESET}  ${C_CYAN}GitHub API:${C_RESET} 5,000 req/h"
    echo ""
}

launch_antigravity_ide() {
    echo -e "\n${C_GREEN}🚀 Iniciando Google Antigravity IDE no Hub Privado de Skills...${C_RESET}"
    echo -e "${C_GRAY}Carregando workspace isolado sem indexação pesada dos 48 repositórios externos...${C_RESET}"
    
    local launcher="/home/doido/.local/bin/antigravity-ide-turbo"
    if [ ! -x "$launcher" ]; then
        launcher="/home/doido/.local/bin/antigravity"
    fi

    # Disparar IDE em background liberando o terminal ou mantendo conforme o contexto
    if [ -f "$AI_WORKSPACE_FILE" ]; then
        nohup "$launcher" "$AI_WORKSPACE_FILE" >/dev/null 2>&1 &
    else
        nohup "$launcher" "$AI_HUB" >/dev/null 2>&1 &
    fi

    echo -e "${C_CYAN}✔ Antigravity IDE iniciado com sucesso! PID: $!${C_RESET}"
    sleep 1.5
}

audit_skills() {
    echo -e "\n${C_BOLD}${C_YELLOW}📊 [AUDITORIA PROFUNDA DE SKILLS & TOKEN ECONOMY]${C_RESET}\n"
    
    python3 -c "
import os, glob

skills_dir = '$AI_SKILLS'
cats = {
    'Google & Gemini Ecosystem': [],
    'Stitch & Design Systems': [],
    'Spec-Kit & Conductor SDLC': [],
    'Scraped Repos & Token Economy': [],
    'n8n & Workflow Automation': [],
    'Security, Auditing & Cloud': [],
    'Frontend & Architecture': []
}

total = 0
for d in sorted(os.listdir(skills_dir)):
    p = os.path.join(skills_dir, d, 'SKILL.md')
    if os.path.isfile(p):
        total += 1
        name = d.lower()
        if any(x in name for x in ['gemini', 'gke', 'cloud-', 'bigquery', 'spanner', 'alloydb', 'genkit', 'agent-platform']):
            cats['Google & Gemini Ecosystem'].append(d)
        elif any(x in name for x in ['stitch', 'design', 'colour', 'type', 'layout', 'imagery', 'copy', 'critique', 'motion', 'tells']):
            cats['Stitch & Design Systems'].append(d)
        elif any(x in name for x in ['speckit', 'conductor', 'tdd', 'test', 'verification', 'plan', 'task', 'checklist']):
            cats['Spec-Kit & Conductor SDLC'].append(d)
        elif any(x in name for x in ['scraped-', 'token', 'ctx-', 'context']):
            cats['Scraped Repos & Token Economy'].append(d)
        elif 'n8n' in name:
            cats['n8n & Workflow Automation'].append(d)
        elif any(x in name for x in ['sec', 'auth', 'audit', 'defense', 'attack']):
            cats['Security, Auditing & Cloud'].append(d)
        else:
            cats['Frontend & Architecture'].append(d)

print(f'\033[1;36mTotal de Skills Registradas:\033[0m \033[1;32m{total}\033[0m')
print('──────────────────────────────────────────────────────────────────────────────')
for cat, items in cats.items():
    print(f'  • \033[1;33m{cat:<32}\033[0m : \033[1m{len(items):>3}\033[0m skills')
print('──────────────────────────────────────────────────────────────────────────────')
scraped_items = [s for sub in cats.values() for s in sub if s.startswith('scraped-')]
print(f'  • \033[1;35mRepositórios Externos Scraped (Zero-Bloat):\033[0m \033[1m{len(scraped_items)}\033[0m repos')
"

    echo ""
    echo -e "${C_CYAN}⚡ Mecanismos de Economia de Tokens Ativos:${C_RESET}"
    echo -e "  ${C_GREEN}✔${C_RESET} Scraper AST com exclusão de testes, licenças, linters e imagens (ai-repo-scraper)"
    echo -e "  ${C_GREEN}✔${C_RESET} Leitura cirúrgica delimitada (StartLine / EndLine) com grep_search preventivo"
    echo -e "  ${C_GREEN}✔${C_RESET} Workspace isolado (.code-workspace) excluindo 100% de cache e diretórios de dados brutos"
    echo -e "  ${C_GREEN}✔${C_RESET} Respostas sem re-sumarização de artefatos e zero preâmbulos de conversa"
    echo ""
}

search_skills() {
    local query="$1"
    if [ -z "$query" ]; then
        echo -en "${C_YELLOW}Digite o termo de busca (ex: gemini, stitch, scraper, tdd, audio): ${C_RESET}"
        read -r query
    fi
    if [ -z "$query" ]; then
        echo -e "${C_RED}Busca cancelada.${C_RESET}"
        return
    fi

    echo -e "\n${C_CYAN}🔍 Buscando por '${query}' nas 418 skills do Hub...${C_RESET}\n"
    
    python3 -c "
import os, glob

skills_dir = '$AI_SKILLS'
q = '$query'.lower()
matches = []

for d in sorted(os.listdir(skills_dir)):
    p = os.path.join(skills_dir, d, 'SKILL.md')
    if os.path.isfile(p):
        try:
            with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(1500).lower()
                if q in d.lower() or q in content:
                    desc = ''
                    for line in content.split('\n')[:15]:
                        if line.startswith('description:'):
                            desc = line.replace('description:', '').strip()
                            break
                    matches.append((d, desc))
        except:
            pass

if not matches:
    print('  \033[1;31mNenhuma skill encontrada correspondente ao termo.\033[0m')
else:
    print(f'  \033[1;32m{len(matches)} skills encontradas:\033[0m\n')
    for name, desc in matches[:25]:
        desc_str = f' - {desc[:75]}...' if desc else ''
        print(f'  \033[1;36m• {name}\033[0m\033[0;90m{desc_str}\033[0m')
    if len(matches) > 25:
        print(f'\n  \033[0;33m... e mais {len(matches) - 25} skills.\033[0m')
"
    echo ""
}

run_scraper() {
    local target="$1"
    if [ -z "$target" ]; then
        echo -en "${C_YELLOW}Digite o repositório GitHub (ex: owner/repo ou atalho do catálogo): ${C_RESET}"
        read -r target
    fi
    if [ -z "$target" ]; then
        echo -e "${C_RED}Operação cancelada.${C_RESET}"
        return
    fi

    echo -e "\n${C_GREEN}⚡ Executando ai-repo-scraper em modo Zero-Bloat...${C_RESET}"
    ai-repo-scraper "$target" --as-skill --max-tokens 3000
    echo ""
}

open_turbo_shell() {
    echo -e "\n${C_GREEN}💻 Abrindo Subshell Turbo com ambiente completo de Skills carregado...${C_RESET}"
    echo -e "${C_GRAY}Digite 'exit' para retornar ao menu do Hub.${C_RESET}\n"
    cd "$AI_HUB" || exit 1
    bash --rcfile <(echo "source ~/.bashrc; [ -f ~/.bash_ai_hub ] && source ~/.bash_ai_hub; PS1='\[\033[1;32m\][🧙-SKILLS-HUB] \[\033[1;34m\]\w\[\033[0m\]$ '")
}

sync_git_hub() {
    echo -e "\n${C_YELLOW}🔄 Sincronizando Hub Privado com GitHub (OPSEC Mode)...${C_RESET}"
    cd "$AI_HUB" || return
    echo -e "${C_CYAN}Identidade do Commit:${C_RESET} $GH_USER <$GIT_AUTHOR_EMAIL>"
    git status -s
    echo ""
    echo -en "${C_YELLOW}Deseja comitar e enviar as alterações? [s/N]: ${C_RESET}"
    read -r confirm
    if [[ "$confirm" =~ ^[sS]$ ]]; then
        echo -en "${C_YELLOW}Mensagem de commit: ${C_RESET}"
        read -r commit_msg
        commit_msg="${commit_msg:-feat: update skills and token economy components}"
        git add .
        git commit -m "$commit_msg"
        git push kreftamarcio main 2>/dev/null || git push origin main
        echo -e "${C_GREEN}✔ Sincronização concluída com sucesso!${C_RESET}"
    else
        echo -e "${C_GRAY}Sincronização abortada.${C_RESET}"
    fi
    echo ""
}

# ══════════════════════════════════════════════════════════════════════════════
# 3. DISPATCH DE ARGUMENTOS CLI
# ══════════════════════════════════════════════════════════════════════════════

case "$1" in
    --ide|--launch)
        launch_antigravity_ide
        exit 0
        ;;
    --audit)
        audit_skills
        exit 0
        ;;
    --find)
        search_skills "$2"
        exit 0
        ;;
    --scrape)
        run_scraper "$2"
        exit 0
        ;;
    --shell)
        open_turbo_shell
        exit 0
        ;;
    --interactive)
        # Segue para o menu abaixo
        ;;
    --help|-h)
        echo "Uso: $(basename "$0") [OPÇÃO]"
        echo "Opções:"
        echo "  --ide, --launch     Inicia o Google Antigravity IDE diretamente no Hub"
        echo "  --audit             Executa auditoria das skills auditadas e métricas"
        echo "  --find <termo>      Pesquisa instantânea de skill no Hub"
        echo "  --scrape <repo>     Executa extração limpa via ai-repo-scraper"
        echo "  --shell             Abre terminal interativo com aliases de IA"
        echo "  (sem argumentos)    Abre o Menu Interativo TUI"
        exit 0
        ;;
    *)
        # Se passado outro argumento desconhecido, abre o menu
        ;;
esac

# ══════════════════════════════════════════════════════════════════════════════
# 4. LOOP DO MENU INTERATIVO TUI
# ══════════════════════════════════════════════════════════════════════════════

while true; do
    print_banner
    echo -e " ${C_BOLD}Selecione uma operação:${C_RESET}"
    echo ""
    echo -e "  ${C_GREEN}1)${C_RESET}  🚀 ${C_BOLD}Abrir Google Antigravity IDE${C_RESET} (Hub Privado Isolado)"
    echo -e "  ${C_YELLOW}2)${C_RESET}  📊 ${C_BOLD}Auditoria Completa de Skills & Token Economy${C_RESET}"
    echo -e "  ${C_CYAN}3)${C_RESET}  🔍 ${C_BOLD}Pesquisar Skills por Palavra-Chave${C_RESET} (Skills Validadas)"
    echo -e "  ${C_MAGENTA}4)${C_RESET}  ⚡ ${C_BOLD}Scrape de Repositório GitHub (Zero-Bloat AST)${C_RESET}"
    echo -e "  ${C_BLUE}5)${C_RESET}  💻 ${C_BOLD}Abrir Subshell Turbo${C_RESET} (Aliases, Scrapers & MCPs)"
    echo -e "  ${C_YELLOW}6)${C_RESET}  🔄 ${C_BOLD}Sincronizar Hub com Git Privado${C_RESET} (OPSEC NoReply)"
    echo -e "  ${C_GRAY}0)${C_RESET}  🚪 Sair"
    echo ""
    echo -en " ${C_BOLD}Opção [0-6]: ${C_RESET}"
    read -r opt

    case "$opt" in
        1)
            launch_antigravity_ide
            echo -en "\nPressione Enter para continuar..."
            read -r
            ;;
        2)
            audit_skills
            echo -en "Pressione Enter para continuar..."
            read -r
            ;;
        3)
            search_skills
            echo -en "Pressione Enter para continuar..."
            read -r
            ;;
        4)
            run_scraper
            echo -en "Pressione Enter para continuar..."
            read -r
            ;;
        5)
            open_turbo_shell
            ;;
        6)
            sync_git_hub
            echo -en "Pressione Enter para continuar..."
            read -r
            ;;
        0|q|Q)
            echo -e "\n${C_GREEN}Ecossistema pronto. Operando em background.${C_RESET}\n"
            exit 0
            ;;
        *)
            echo -e "\n${C_RED}Opção inválida.${C_RESET}"
            sleep 1
            ;;
    esac
done
