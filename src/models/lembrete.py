import datetime
from peewee import (
    BooleanField,
    CharField,
    DateField,
    DateTimeField,
    IntegerField,
    TextField,
)
from . import BaseModel


OPCOES_ANTECEDENCIA = [
    (15, "15 minutos antes"),
    (30, "30 minutos antes"),
    (60, "1 hora antes"),
    (1440, "1 dia antes"),
    (0, "Apenas na hora exata"),
]

MAPA_ROTULO_ANTECEDENCIA = dict(OPCOES_ANTECEDENCIA)


class Lembrete(BaseModel):
    titulo = CharField()
    descricao = TextField(default="")
    data_evento = DateField()
    hora_evento = CharField()  # Formato "HH:MM"
    antecedencia_minutos = IntegerField(default=15)  # 0, 15, 30, 60, 1440
    notificado_antecedencia = BooleanField(default=False)
    notificado_hora_exata = BooleanField(default=False)
    concluido = BooleanField(default=False)
    criado_em = DateTimeField(default=datetime.datetime.now)

    @property
    def data_pura(self) -> datetime.date:
        if isinstance(self.data_evento, datetime.datetime):
            return self.data_evento.date()
        if isinstance(self.data_evento, datetime.date):
            return self.data_evento
        return datetime.date.fromisoformat(str(self.data_evento))

    @property
    def datetime_evento(self) -> datetime.datetime:
        partes = (self.hora_evento or "09:00").split(":")
        hora = int(partes[0]) if len(partes) >= 1 and partes[0].isdigit() else 9
        minuto = int(partes[1]) if len(partes) >= 2 and partes[1].isdigit() else 0
        hora = max(0, min(23, hora))
        minuto = max(0, min(59, minuto))
        return datetime.datetime.combine(
            self.data_pura, datetime.time(hour=hora, minute=minuto)
        )

    @property
    def datetime_aviso_antecipado(self) -> datetime.datetime | None:
        if not self.antecedencia_minutos or self.antecedencia_minutos <= 0:
            return None
        return self.datetime_evento - datetime.timedelta(
            minutes=int(self.antecedencia_minutos)
        )

    @property
    def rotulo_antecedencia(self) -> str:
        return MAPA_ROTULO_ANTECEDENCIA.get(
            int(self.antecedencia_minutos or 0),
            f"{self.antecedencia_minutos} min antes",
        )

    def __str__(self):
        return f"{self.data_pura.strftime('%d/%m/%Y')} {self.hora_evento} - {self.titulo}"
