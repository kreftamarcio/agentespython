---
name: asyncio-taskgroup-structured-concurrency
description: Padrão moderno de concorrência estruturada do Python 3.11+ eliminando corrotinas órfãs ou silenciosamente travadas.
---
# Python 3.11+ asyncio.TaskGroup Structured Concurrency
Garante que se uma tarefa falhar, todas as demais sejam canceladas de forma limpa e coordenada.
