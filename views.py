"""Views: cada função aqui trata uma rota e devolve uma resposta HTTP pronta.

O `servidor.py` apenas roteia as requisições; toda a lógica mora neste módulo.
"""

import database
from utils import (
    build_response,
    escape_html,
    extract_body,
    extract_method,
    extract_query_params,
    load_template,
    parse_form_data,
)


def redirect_home():
    """Redireciona para a página inicial.

    Padrão POST/Redirect/GET: evita reenviar o formulário ao recarregar.
    """
    return build_response('', status_code=303, headers={'Location': '/'})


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
        return redirect_home()

    cards = ''.join(render_note(note) for note in database.list_notes())
    page = load_template('index.html').format(cards=cards)
    return build_response(page)


def parse_id(value):
    """Converte o id recebido do navegador em número. Devolve None se não for um."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def find_note(request):
    """Busca a anotação pedida na query string. Ex.: '/delete?id=3'."""
    note_id = parse_id(extract_query_params(request).get('id'))
    return database.get_note(note_id) if note_id is not None else None


def edit(request):
    """Rota '/edit': mostra o formulário preenchido (GET) e salva (POST)."""
    if extract_method(request) == 'POST':
        form_data = parse_form_data(extract_body(request))
        note_id = parse_id(form_data.get('id'))
        if note_id is not None:
            database.update_note(
                note_id,
                form_data.get('titulo', '').strip(),
                form_data.get('detalhes', '').strip(),
            )
        return redirect_home()

    note = find_note(request)
    if note is None:
        return not_found(request)

    page = load_template('edit.html').format(
        id=note['id'],
        titulo=escape_html(note['titulo']),
        detalhes=escape_html(note['detalhes']),
    )
    return build_response(page)


def delete(request):
    """Rota '/delete': confirma (GET) e efetiva (POST) a exclusão de uma anotação."""
    if extract_method(request) == 'POST':
        form_data = parse_form_data(extract_body(request))
        note_id = parse_id(form_data.get('id'))
        if note_id is not None:
            database.delete_note(note_id)
        return redirect_home()

    note = find_note(request)
    if note is None:
        return not_found(request)

    page = load_template('delete.html').format(
        id=note['id'],
        titulo=escape_html(note['titulo']),
        detalhes=escape_html(note['detalhes']),
    )
    return build_response(page)


def not_found(request):
    """Rota inexistente: responde com o status 404 e a página de erro."""
    return build_response(load_template('404.html'), status_code=404)
