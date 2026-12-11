from models.anotacao import Anotacao
from models.item_tarefa import ItemTarefa
from models.pasta import Pasta
from state.app_state import AppState


class NotasViewModel:
    def __init__(self):
        self.app_state = AppState()

    @property
    def pastas(self) -> list[Pasta]:
        return self.app_state.pastas

    @property
    def anotacoes(self) -> list[Anotacao]:
        return self.app_state.anotacoes

    def obter_pasta_por_id(self, pasta_id: int | None) -> Pasta | None:
        if pasta_id is None:
            return None
        for p in self.app_state.pastas:
            if p.id == pasta_id:
                return p
        return None

    def obter_anotacao_por_id(self, nota_id: int) -> Anotacao | None:
        for nota in self.app_state.anotacoes:
            if nota.id == nota_id:
                return nota
        return self.app_state.db_manager.obter_anotacao(nota_id)

    def itens_da_anotacao(self, nota_id: int) -> list[ItemTarefa]:
        return self.app_state.itens_por_anotacao.get(nota_id, [])

    def resumo_tarefas_anotacao(self, nota_id: int) -> tuple[int, int]:
        """Retorna (concluidas, total) de itens de uma anotação de tarefas"""
        itens = self.itens_da_anotacao(nota_id)
        total = len(itens)
        concluidas = sum(1 for i in itens if i.concluida)
        return concluidas, total

    @property
    def total_tarefas_pendentes(self) -> int:
        """Total de itens de tarefa não concluídos em todas as anotações"""
        pendentes = 0
        for nota in self.app_state.anotacoes:
            if nota.tipo == "tarefa":
                for item in self.itens_da_anotacao(nota.id):
                    if not item.concluida:
                        pendentes += 1
        return pendentes

    def contar_anotacoes_na_pasta(self, filtro_pasta: str | int) -> int:
        if filtro_pasta == "todas":
            return len(self.app_state.anotacoes)
        if filtro_pasta == "sem_pasta":
            return sum(1 for n in self.app_state.anotacoes if n.pasta_id is None)
        return sum(1 for n in self.app_state.anotacoes if n.pasta_id == filtro_pasta)

    def filtrar_anotacoes(
        self,
        filtro_pasta: str | int = "todas",
        filtro_tipo: str = "todos",
        busca: str = "",
    ) -> list[Anotacao]:
        resultado = []
        termo = busca.strip().lower()

        for nota in self.app_state.anotacoes:
            if filtro_pasta == "sem_pasta" and nota.pasta_id is not None:
                continue
            elif isinstance(filtro_pasta, int) and nota.pasta_id != filtro_pasta:
                continue

            if filtro_tipo == "tarefa" and nota.tipo != "tarefa":
                continue
            elif filtro_tipo == "documento" and nota.tipo != "documento":
                continue

            if termo:
                encontrou_titulo = termo in nota.titulo.lower()
                encontrou_conteudo = termo in (nota.conteudo or "").lower()
                encontrou_itens = False
                if nota.tipo == "tarefa":
                    encontrou_itens = any(
                        termo in item.texto.lower()
                        for item in self.itens_da_anotacao(nota.id)
                    )
                if not (encontrou_titulo or encontrou_conteudo or encontrou_itens):
                    continue

            resultado.append(nota)

        return resultado
