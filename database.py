"""Acesso ao banco de dados SQLite do Get-it.

Substitui o armazenamento em JSON: as anotações passam a viver na tabela
`notes` do arquivo `data/getit.db`. Só depende da biblioteca padrão.
"""

import sqlite3
from pathlib import Path

from utils import load_data

DATA_DIR = Path(__file__).parent / 'data'
DATABASE_FILE = DATA_DIR / 'getit.db'
SEED_FILE = 'notes.json'

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    detalhes TEXT NOT NULL
)
"""


def connect():
    """Abre uma conexão com o banco, devolvendo linhas acessíveis por nome."""
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def setup():
    """Cria a tabela e, na primeira execução, importa o antigo notes.json."""
    DATA_DIR.mkdir(exist_ok=True)

    with connect() as connection:
        connection.execute(CREATE_TABLE)

        already_populated = connection.execute(
            'SELECT COUNT(*) FROM notes'
        ).fetchone()[0]

        if not already_populated:
            connection.executemany(
                'INSERT INTO notes (id, titulo, detalhes) VALUES (?, ?, ?)',
                [
                    (note['id'], note['titulo'], note['detalhes'])
                    for note in load_data(SEED_FILE)
                ],
            )


def list_notes():
    """Devolve todas as anotações, na ordem em que foram criadas."""
    with connect() as connection:
        rows = connection.execute(
            'SELECT id, titulo, detalhes FROM notes ORDER BY id'
        ).fetchall()

    return [dict(row) for row in rows]


def get_note(note_id):
    """Devolve uma anotação pelo id, ou None se ela não existir."""
    with connect() as connection:
        row = connection.execute(
            'SELECT id, titulo, detalhes FROM notes WHERE id = ?', (note_id,)
        ).fetchone()

    return dict(row) if row is not None else None


def update_note(note_id, titulo, detalhes):
    """Grava o novo título e detalhes da anotação de id informado."""
    with connect() as connection:
        connection.execute(
            'UPDATE notes SET titulo = ?, detalhes = ? WHERE id = ?',
            (titulo, detalhes, note_id),
        )


def delete_note(note_id):
    """Apaga a anotação de id informado."""
    with connect() as connection:
        connection.execute('DELETE FROM notes WHERE id = ?', (note_id,))


def create_note(titulo, detalhes):
    """Insere uma anotação e devolve o id gerado pelo banco."""
    with connect() as connection:
        cursor = connection.execute(
            'INSERT INTO notes (titulo, detalhes) VALUES (?, ?)',
            (titulo, detalhes),
        )

    return cursor.lastrowid
