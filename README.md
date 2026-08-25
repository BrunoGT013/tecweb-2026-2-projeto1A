# Get-it — Projeto 1A

Tecnologias Web — Insper 2026/2

**Aluno:** Bruno G. Tiezzi

Aplicação de anotações (estilo post-it) servida por um servidor HTTP escrito do
zero em Python, usando apenas `socket`.

## Como executar

```bash
python servidor.py
```

Depois abra <http://localhost:8080>.

Não há dependências externas — apenas a biblioteca padrão do Python 3.

## Estrutura

```
servidor.py              # loop de sockets e roteamento (só roteia)
views.py                 # uma função por rota, com toda a lógica
utils.py                 # funções auxiliares (rotas, templates, dados, respostas)
data/notes.json          # armazenamento das anotações
getit.css                # estilo da aplicação
getit.js                 # sorteio de cor/rotação dos cartões (não modificar)
img/logo-getit.png       # logo
templates/
  index.html             # página principal
  components/note.html   # cartão de uma anotação
```

## Status das tarefas

- [x] Handout 01 — servidor, rotas, arquivos estáticos, MVC e formulário de criação
- [x] Tarefa 1 — Estilo (CSS)
- [ ] Tarefa 2 — Persistência com SQLite
- [ ] Tarefa 3 — Deletar anotações
- [ ] Tarefa 4 — Editar anotações
