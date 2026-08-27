"""Servidor HTTP do Get-it.

Responsabilidade única: aceitar conexões, descobrir qual rota foi pedida e
entregar o trabalho para o `views.py` (ou servir um arquivo estático).
"""

import socket
from pathlib import Path

import database
import views
from utils import (
    build_response,
    extract_route,
    guess_content_type,
    read_file,
    receive_request,
)

SERVER_HOST = '0.0.0.0'
SERVER_PORT = 8080
SERVER_DIR = Path(__file__).parent.resolve()

# Pastas cujos arquivos podem ser entregues diretamente ao navegador.
STATIC_DIRS = ('img',)
STATIC_FILES = ('getit.css', 'getit.js')

ROUTES = {
    '': views.index,
    'edit': views.edit,
    'delete': views.delete,
}


def is_static(route):
    """Diz se a rota corresponde a um arquivo estático permitido."""
    return route in STATIC_FILES or route.split('/')[0] in STATIC_DIRS


def serve_static(route):
    """Devolve a resposta com o conteúdo de um arquivo estático, ou None."""
    filepath = (SERVER_DIR / route).resolve()

    # Impede que rotas como '../../senha.txt' escapem da pasta do servidor.
    if SERVER_DIR not in filepath.parents or not filepath.is_file():
        return None

    return build_response(
        read_file(filepath),
        headers={'Content-Type': guess_content_type(filepath)},
    )


def handle_request(request):
    """Escolhe quem responde a requisição: um arquivo estático ou uma view."""
    route = extract_route(request)

    if is_static(route):
        response = serve_static(route)
        if response is not None:
            return response

    view = ROUTES.get(route, views.not_found)
    return view(request)


def main():
    database.setup()

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((SERVER_HOST, SERVER_PORT))
    server_socket.listen()

    print(f'Servidor escutando em (ctrl+click): http://localhost:{SERVER_PORT}')

    try:
        while True:
            client_connection, client_address = server_socket.accept()
            try:
                request = receive_request(client_connection)
                if request.strip():
                    client_connection.sendall(handle_request(request))
            finally:
                client_connection.close()
    except KeyboardInterrupt:
        print('\nServidor encerrado.')
    finally:
        server_socket.close()


if __name__ == '__main__':
    main()
