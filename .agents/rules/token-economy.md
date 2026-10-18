# Regra: Economia Máxima de Tokens

## Princípios
- Cada token enviado ao Gemini tem custo. Otimizar é obrigatório.
- Preferir leitura cirúrgica (linhas específicas) em vez de arquivos inteiros.
- Ao importar repositórios externos, SEMPRE usar `ai-repo-scraper` primeiro.
- Skills devem ter no máximo 4000 tokens (ideal: 2000-3000).
- Nunca duplicar conteúdo entre skill e resposta — referenciar o artefato.

## Anti-Padrões (PROIBIDOS)
- Ler todos os arquivos de um repositório de referência sequencialmente.
- Copiar READMEs inteiros com badges, licenças e seções de contribuição.
- Repetir código que já foi mostrado em um artefato.
- Indexar pastas de `node_modules`, `data/`, `examples/data/`.
