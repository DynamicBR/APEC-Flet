import calendar
import datetime
from models.lembrete import Lembrete
from state.app_state import AppState


NOMES_MESES = [
    "",
    "Janeiro",
    "Fevereiro",
    "Março",
    "Abril",
    "Maio",
    "Junho",
    "Julho",
    "Agosto",
    "Setembro",
    "Outubro",
    "Novembro",
    "Dezembro",
]

NOMES_DIAS_SEMANA_CURTOS = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]

NOMES_DIAS_SEMANA_COMPLETOS = [
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo",
]


def formatar_data_extenso(d: datetime.date) -> str:
    dia_semana = NOMES_DIAS_SEMANA_COMPLETOS[d.weekday()]
    mes = NOMES_MESES[d.month]
    return f"{dia_semana}, {d.day:02d} de {mes} de {d.year}"


class AgendaViewModel:
    def __init__(self):
        self.app_state = AppState()
        self._cal = calendar.Calendar(firstweekday=6)  # Domingo como primeiro dia

    @property
    def lembretes(self) -> list[Lembrete]:
        return self.app_state.lembretes

    @property
    def total_ativos(self) -> int:
        return sum(1 for lmb in self.app_state.lembretes if not lmb.concluido)

    @property
    def pendentes_hoje(self) -> int:
        hoje = datetime.date.today()
        return sum(
            1
            for lmb in self.app_state.lembretes
            if (not lmb.concluido) and lmb.data_pura == hoje
        )

    def gerar_grade_mes(
        self, ano: int, mes: int
    ) -> list[list[datetime.date | None]]:
        """Gera matriz de semanas (Dom..Sáb) com None para dias fora do mês."""
        semanas: list[list[datetime.date | None]] = []
        for semana in self._cal.monthdatescalendar(ano, mes):
            linha = [d if d.month == mes else None for d in semana]
            semanas.append(linha)
        return semanas

    def resumo_dias_no_mes(self, ano: int, mes: int) -> dict[int, tuple[int, int]]:
        """Retorna {dia: (pendentes, total)} para exibir indicadores no calendário."""
        mapa: dict[int, list[int]] = {}
        for lmb in self.app_state.lembretes:
            d = lmb.data_pura
            if d.year == ano and d.month == mes:
                if d.day not in mapa:
                    mapa[d.day] = [0, 0]
                if not lmb.concluido:
                    mapa[d.day][0] += 1
                mapa[d.day][1] += 1
        return {dia: (vals[0], vals[1]) for dia, vals in mapa.items()}

    def lembretes_do_dia(self, data: datetime.date) -> list[Lembrete]:
        return [lmb for lmb in self.app_state.lembretes if lmb.data_pura == data]

    def proximos_lembretes(self, limite: int = 5) -> list[Lembrete]:
        hoje = datetime.date.today()
        futuros = [
            lmb
            for lmb in self.app_state.lembretes
            if (not lmb.concluido) and lmb.data_pura >= hoje
        ]
        futuros.sort(key=lambda lmb: lmb.datetime_evento)
        return futuros[:limite]
