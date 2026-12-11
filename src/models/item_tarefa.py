import datetime
from peewee import BooleanField, CharField, DateTimeField, ForeignKeyField, IntegerField
from . import BaseModel
from .anotacao import Anotacao


class ItemTarefa(BaseModel):
    anotacao = ForeignKeyField(Anotacao, backref="itens", on_delete="CASCADE")
    texto = CharField()
    concluida = BooleanField(default=False)
    ordem = IntegerField(default=0)
    criado_em = DateTimeField(default=datetime.datetime.now)

    def __str__(self):
        status = "✓" if self.concluida else "○"
        return f"{status} {self.texto}"
