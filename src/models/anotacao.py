import datetime
from peewee import (
    BooleanField,
    CharField,
    DateTimeField,
    ForeignKeyField,
    IntegerField,
    TextField,
)
from . import BaseModel
from .pasta import Pasta


class Anotacao(BaseModel):
    titulo = CharField()
    tipo = CharField()  # "tarefa" ou "documento"
    conteudo = TextField(default="")
    pasta = ForeignKeyField(Pasta, backref="anotacoes", null=True, on_delete="SET NULL")

    # Configurações de formatação do editor de documentos ("estilo Word")
    doc_font_size = IntegerField(default=16)
    doc_bold = BooleanField(default=False)
    doc_italic = BooleanField(default=False)
    doc_underline = BooleanField(default=False)
    doc_align = CharField(default="left")  # "left", "center", "right", "justify"
    doc_spans = TextField(default="[]")  # Formatação por trecho selecionado (JSON)

    criado_em = DateTimeField(default=datetime.datetime.now)
    atualizado_em = DateTimeField(default=datetime.datetime.now)

    def __str__(self):
        return f"[{self.tipo}] {self.titulo}"
