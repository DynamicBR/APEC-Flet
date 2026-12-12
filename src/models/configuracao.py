from peewee import CharField, FloatField, IntegerField
from . import BaseModel


class Configuracao(BaseModel):
    salario = FloatField(default=0.0)
    frequencia = IntegerField(default=1)
    periodo = CharField(default="Mensal")
    tema = CharField(default="dark")  # "dark" ou "light"
