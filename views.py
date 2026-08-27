"""Views: cada função aqui trata uma rota e devolve uma resposta HTTP pronta.

O `servidor.py` apenas roteia as requisições; toda a lógica mora neste módulo.
"""

import database
from utils import (
    build_response,
    escape_html,
    extract_body,
    extract_method,
    load_template,
    parse_form_data,
)


def render_note(note):
    """Renderiza um único cartão de anotação."""
    template = load_template('components/note.html')
    return template.format(
        id=note['id'],
        titulo=escape_html(note['titulo']),
        detalhes=escape_html(note['detalhes']),
    )


def index(request):
    """Rota '/': lista as anotações (GET) e cria uma nova anotação (POST)."""
    if extract_method(request) == 'POST':
        form_data = parse_form_data(extract_body(request))
        database.create_note(
            form_data.get('titulo', '').strip(),
            form_data.get('detalhes', '').strip(),
        )
        # Padrão POST/Redirect/GET: evita reenviar o formulário ao recarregar.
        return build_response('', status_code=303, headers={'Location': '/'})

    cards = ''.join(render_note(note) for note in database.list_notes())
    page = load_template('index.html').format(cards=cards)
    return build_response(page)


def not_found(request):
    """Rota inexistente: responde com o status 404."""
    return build_response('<h1>404 - Página não encontrada</h1>', status_code=404)
