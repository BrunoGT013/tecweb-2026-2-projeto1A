"""Acesso ao banco de dados SQLite do Get-it.

Segue o handout de persistência de dados: a dataclass `Note` representa uma
anotação e a classe `Database` guarda a conexão e as operações sobre a tabela.
"""

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from utils import load_data

DATA_DIR = Path(__file__).parent / 'data'
DATABASE_FILE = DATA_DIR / 'getit.db'
SEED_FILE = 'notes.json'

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS note (
    id INTEGER PRIMARY KEY,
    title TEXT,
    content TEXT NOT NULL
)
"""


@dataclass
class Note:
    """Uma anotação do Get-it."""

    id: int = None
    title: str = None
    content: str = ''


class Database:
    """Conexão com o banco e operações sobre a tabela `note`."""

    def __init__(self, filename=DATABASE_FILE):
        self.conn = sqlite3.connect(filename)
        self.conn.execute(CREATE_TABLE)
        self.conn.commit()

        if not self.get_all():
            self.seed()

    def add(self, note):
        """Insere uma anotação. O id é gerado pelo próprio banco."""
        self.conn.execute(
            'INSERT INTO note (title, content) VALUES (?, ?)',
            (note.title, note.content),
        )
        self.conn.commit()

    def get_all(self):
        """Devolve todas as anotações como uma lista de objetos `Note`."""
        cursor = self.conn.execute('SELECT id, title, content FROM note')
        return [Note(linha[0], linha[1], linha[2]) for linha in cursor]

    def get(self, note_id):
        """Devolve a anotação de um id como `Note`, ou None se ela não existir."""
        cursor = self.conn.execute(
            'SELECT id, title, content FROM note WHERE id = ?', (note_id,)
        )
        linha = cursor.fetchone()
        return Note(linha[0], linha[1], linha[2]) if linha is not None else None

    def update(self, entry):
        """Grava o título e o conteúdo da anotação recebida, achada pelo id."""
        self.conn.execute(
            'UPDATE note SET title = ?, content = ? WHERE id = ?',
            (entry.title, entry.content, entry.id),
        )
        self.conn.commit()

    def delete(self, note_id):
        """Apaga a anotação de id informado."""
        self.conn.execute('DELETE FROM note WHERE id = ?', (note_id,))
        self.conn.commit()

    def seed(self):
        """Popula o banco vazio com as anotações iniciais do arquivo JSON."""
        for note in load_data(SEED_FILE):
            self.add(Note(title=note['titulo'], content=note['detalhes']))
