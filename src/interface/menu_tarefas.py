"""Menu de tarefas: só coleta entradas e mostra mensagens."""

from .menu import Menu

ROTULOS_FAIXA = {
    "alta": "ALTA atenção",
    "media": "MÉDIA atenção",
    "baixa": "BAIXA atenção",
}


class MenuTarefas(Menu):
    titulo = "TAREFAS"

    def __init__(self, servico, leitor=None):
        super().__init__(leitor)
        self._servico = servico

    def opcoes(self):
        return {
            "1": ("Adicionar", self.adicionar),
            "2": ("Listar", self.listar),
            "3": ("Prioridades", self.mostrar_prioridades),
            "4": ("Alertas", self.mostrar_alertas),
            "5": ("Editar", self.editar),
            "6": ("Concluir", self.concluir),
            "7": ("Reabrir", self.reabrir),
        }

    # --- apoio ---

    def _resumo(self, tarefa):
        nome = self._servico.nome_disciplina(tarefa.disciplina_id)
        return tarefa.resumo(nome)

    def _mostrar_disciplinas(self, disciplinas):
        print("Disciplinas cadastradas:")

        for disciplina in disciplinas:
            print(f"  [{disciplina.id}] {disciplina.nome}")

    def _cancelar(self):
        self._leitor.mostrar_aviso("Cadastro cancelado.")

    # --- opções ---

    def adicionar(self):
        titulo = self._leitor.ler_texto("Título: ")
        descricao = self._leitor.ler_texto("Descrição: ")

        tipo = self._leitor.escolher(
            "Tipo da tarefa:", self._servico.TIPOS, permitir_vazio=True,
        )

        if tipo is None:
            self._cancelar()
            return

        disciplina_id = None

        if tipo == "academica":
            disciplinas = self._servico.listar_disciplinas()

            if disciplinas:
                self._mostrar_disciplinas(disciplinas)

                vincular = self._leitor.escolher(
                    "Deseja vincular a tarefa a uma disciplina?",
                    ("sim", "nao"),
                    permitir_vazio=True,
                )

                if vincular is None:
                    self._cancelar()
                    return

                if vincular == "sim":
                    disciplina_id = self._leitor.ler_id("ID da disciplina: ")

                    if disciplina_id is None:
                        return
            else:
                self._leitor.mostrar_aviso(
                    "Nenhuma disciplina cadastrada. A tarefa será criada sem disciplina."
                )

        prazo = self._leitor.ler_texto("Prazo (AAAA-MM-DD): ")

        importancia = self._leitor.escolher(
            "Importância:", self._servico.IMPORTANCIAS, permitir_vazio=True,
        )

        if importancia is None:
            self._cancelar()
            return

        tarefa = self._servico.adicionar(
            titulo, descricao, tipo, disciplina_id, prazo, importancia,
        )

        self._leitor.mostrar_ok("Tarefa adicionada com sucesso.")
        print(self._resumo(tarefa))

    def listar(self):
        if not self._servico.listar():
            self._leitor.mostrar_aviso("Nenhuma tarefa cadastrada.")
            return

        filtro = self._leitor.escolher(
            "Mostrar quais tarefas?",
            ("todas", "pendente", "concluida"),
            permitir_vazio=True,
        )

        if filtro is None:
            return

        status = None if filtro == "todas" else filtro
        encontradas = self._servico.listar(status=status)

        if not encontradas:
            self._leitor.mostrar_aviso("Nenhuma tarefa encontrada com esse filtro.")
            return

        for tarefa in encontradas:
            print(self._resumo(tarefa))

    def mostrar_prioridades(self):
        itens = self._servico.prioridades()

        if not itens:
            self._leitor.mostrar_aviso("Nenhuma tarefa pendente.")
            return

        for tarefa, prioridade in itens:
            rotulo = ROTULOS_FAIXA[prioridade.faixa]
            print(f"[{rotulo} | {prioridade.pontuacao} pts] {self._resumo(tarefa)}")

    def mostrar_alertas(self):
        print("\nTarefas atrasadas:")
        self._mostrar_lista_de_alertas(self._servico.atrasadas())

        print("\nTarefas próximas (hoje até 7 dias):")
        self._mostrar_lista_de_alertas(self._servico.proximas())

    def _mostrar_lista_de_alertas(self, tarefas):
        if not tarefas:
            print("  [AVISO] Nenhuma.")
            return

        for tarefa in tarefas:
            print(" ", self._resumo(tarefa))

    def editar(self):
        tarefa_id = self._leitor.ler_id("ID da tarefa: ")

        if tarefa_id is None:
            return

        tarefa = self._servico.buscar(tarefa_id)

        print("Deixe em branco para manter o valor atual.")

        alteracoes = {}

        titulo = self._leitor.ler_texto(f"Título [{tarefa.titulo}]: ")

        if titulo:
            alteracoes["titulo"] = titulo

        descricao = self._leitor.ler_texto(f"Descrição [{tarefa.descricao}]: ")

        if descricao:
            alteracoes["descricao"] = descricao

        prazo = self._leitor.ler_texto(f"Prazo [{tarefa.prazo}] (AAAA-MM-DD): ")

        if prazo:
            alteracoes["prazo"] = prazo

        importancia = self._leitor.escolher(
            f"Importância [{tarefa.importancia}] (Enter mantém):",
            self._servico.IMPORTANCIAS,
            permitir_vazio=True,
        )

        if importancia is not None:
            alteracoes["importancia"] = importancia

        if tarefa.tipo == "academica":
            disciplinas = self._servico.listar_disciplinas()

            if disciplinas:
                self._mostrar_disciplinas(disciplinas)

                print("Disciplina:")
                print("  Enter - manter atual")
                print("  0 - remover vínculo")
                print("  ID - vincular/trocar disciplina")

                texto_id = self._leitor.ler_texto(
                    f"Disciplina atual [{tarefa.disciplina_id}]: "
                )

                if texto_id == "0":
                    alteracoes["disciplina_id"] = None

                elif texto_id:
                    if not texto_id.isdigit() or int(texto_id) <= 0:
                        self._leitor.mostrar_erro("ID inválido.")
                        return

                    alteracoes["disciplina_id"] = int(texto_id)
            else:
                self._leitor.mostrar_aviso("Nenhuma disciplina cadastrada.")

        if not alteracoes:
            self._leitor.mostrar_aviso("Nada foi alterado.")
            return

        atualizada = self._servico.atualizar(tarefa.id, **alteracoes)

        self._leitor.mostrar_ok("Tarefa atualizada com sucesso.")
        print(self._resumo(atualizada))

    def concluir(self):
        tarefa_id = self._leitor.ler_id("ID da tarefa: ")

        if tarefa_id is None:
            return

        tarefa = self._servico.concluir(tarefa_id)

        self._leitor.mostrar_ok("Tarefa concluída com sucesso.")
        print(self._resumo(tarefa))

    def reabrir(self):
        tarefa_id = self._leitor.ler_id("ID da tarefa: ")

        if tarefa_id is None:
            return

        tarefa = self._servico.reabrir(tarefa_id)

        self._leitor.mostrar_ok("Tarefa reaberta com sucesso.")
        print(self._resumo(tarefa))
