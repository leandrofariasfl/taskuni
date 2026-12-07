# Testes do TASKUNI

Rodar tudo (na raiz do projeto):

    python -m unittest discover -s tests -t .

Rodar um arquivo só:

    python -m unittest tests.models.test_disciplina -v

Regras:
1. Não altere um teste para ele passar. Se achar que o teste está errado, avise o grupo.
2. `tests/ajudantes.py` tem classes falsas só para testar as bases. Não vai para `src/`.
3. Cada pessoa cria os testes da sua trilha seguindo o mesmo padrão (ver `test_repositorio.py`).

Contrato extra que estes testes exigem (além do que está no ClickUp):
- `EntidadeBase.definir_id(id)`: usado pelo repositório; erro se o id já existir.
- `Repositorio`: `_nome_arquivo()` e `_entidade_de(dados)` abstratos.
  `atualizar` e `remover` lançam `ErroDeNegocio` se o id não existir; `buscar` devolve `None`.
- `Atividade.origem(nome_disciplina=None)` e `resumo(nome_disciplina=None)`.
  `Tarefa.resumo` aceita também `hoje=None`.
- Datas entram como texto "AAAA-MM-DD" (ou `date`) e ficam como `date`.
- `Avaliacao.de_dict` aceita `disciplina_id = None` (avaliação órfã) e ignora campos desconhecidos.
