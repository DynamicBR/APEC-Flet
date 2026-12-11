import datetime
from peewee import CharField, DateTimeField
from . import BaseModel


class Pasta(BaseModel):
    nome = CharField()
    cor = CharField(default="BLUE_400")
    criado_em = DateTimeField(default=datetime.datetime.now)

    def __str__(self):
        return self.nome
