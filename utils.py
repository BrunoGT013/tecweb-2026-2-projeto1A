"""Funções auxiliares usadas pelo servidor e pelas views."""

import json
from pathlib import Path
from urllib.parse import unquote_plus

# Tipos de conteúdo dos arquivos estáticos que o servidor sabe entregar.
CONTENT_TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.js': 'text/javascript; charset=utf-8',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon',
}

STATUS_MESSAGES = {
    200: 'OK',
    303: 'See Other',
    404: 'Not Found',
}

SERVER_DIR = Path(__file__).parent
TEMPLATES_DIR = SERVER_DIR / 'templates'
DATA_DIR = SERVER_DIR / 'data'


def receive_request(client_connection):
    """Lê a requisição HTTP completa (cabeçalho + corpo) de uma conexão.

    O corpo de um POST pode chegar em um pacote separado do cabeçalho, por isso
    lemos o cabeçalho primeiro e depois exatamente os bytes de Content-Length.
    """
    data = b''
    while b'\r\n\r\n' not in data:
        chunk = client_connection.recv(1024)
        if not chunk:
            return data.decode('utf-8', errors='replace')
        data += chunk

    header, _, body = data.partition(b'\r\n\r\n')
    content_length = 0
    for line in header.decode('utf-8', errors='replace').split('\r\n'):
        if line.lower().startswith('content-length:'):
            content_length = int(line.split(':', 1)[1].strip())

    while len(body) < content_length:
        chunk = client_connection.recv(1024)
        if not chunk:
            break
        body += chunk

    return (header + b'\r\n\r\n' + body).decode('utf-8', errors='replace')


def extract_method(request):
    """Retorna o método HTTP da requisição. Ex.: 'GET' ou 'POST'."""
    return request.split(' ', 1)[0]


def extract_route(request):
    """Retorna a rota pedida, sem a barra inicial.

    Ex.: 'GET /img/logo-getit.png HTTP/1.1' -> 'img/logo-getit.png'
    """
    route = request.split(' ')[1]
    route = route.split('?')[0]
    return route.lstrip('/')


def extract_query_params(request):
    """Retorna os parâmetros da query string como dicionário.

    Ex.: 'GET /delete?id=3 HTTP/1.1' -> {'id': '3'}
    """
    path = request.split(' ')[1]
    if '?' not in path:
        return {}
    return parse_form_data(path.split('?', 1)[1])


def extract_body(request):
    """Retorna o corpo da requisição (o que vem depois da linha em branco)."""
    return request.partition('\r\n\r\n')[2]


def parse_form_data(body):
    """Converte 'titulo=Oi&detalhes=Tudo+bem' em {'titulo': 'Oi', 'detalhes': 'Tudo bem'}."""
    form_data = {}
    for pair in body.split('&'):
        if not pair:
            continue
        key, _, value = pair.partition('=')
        form_data[unquote_plus(key)] = unquote_plus(value)
    return form_data


def read_file(filepath):
    """Lê o conteúdo binário de um arquivo. Recebe um objeto Path."""
    with open(filepath, 'rb') as file:
        return file.read()


def load_template(name):
    """Carrega um arquivo HTML da pasta templates/ como texto."""
    return read_file(TEMPLATES_DIR / name).decode('utf-8')


def load_data(name):
    """Carrega e converte um arquivo JSON da pasta data/. Ex.: 'notes.json'."""
    filepath = DATA_DIR / name
    if not filepath.is_file():
        return []
    return json.loads(read_file(filepath).decode('utf-8'))


def save_data(name, content):
    """Grava um objeto Python como JSON na pasta data/."""
    with open(DATA_DIR / name, 'w', encoding='utf-8') as file:
        json.dump(content, file, ensure_ascii=False, indent=2)


def guess_content_type(filepath):
    """Descobre o Content-Type a partir da extensão do arquivo."""
    return CONTENT_TYPES.get(filepath.suffix.lower(), 'application/octet-stream')


def build_response(body, status_code=200, headers=None):
    """Monta uma resposta HTTP completa (em bytes) pronta para ser enviada."""
    if isinstance(body, str):
        body = body.encode('utf-8')

    headers = dict(headers or {})
    headers.setdefault('Content-Type', 'text/html; charset=utf-8')
    headers['Content-Length'] = len(body)

    status_message = STATUS_MESSAGES.get(status_code, 'OK')
    response = f'HTTP/1.1 {status_code} {status_message}\r\n'
    for key, value in headers.items():
        response += f'{key}: {value}\r\n'
    response += '\r\n'

    return response.encode('utf-8') + body


def escape_html(text):
    """Escapa caracteres especiais para que o texto do usuário não quebre o HTML."""
    return (
        str(text)
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
    )
