# TASKUNI

Sistema acadêmico em Python para o estudante organizar **disciplinas, conteúdos, tarefas, avaliações e sessões de estudo**.

Projeto da disciplina de **Laboratório de Programação**, desenvolvido em equipe (5 integrantes) com **Programação Orientada a Objetos**, persistência em JSON e Git/GitHub.

> Este documento explica **como o sistema está organizado e como cada peça se encaixa**. Leia antes de escrever qualquer código.

---

## Sumário

1. [Como executar](#1-como-executar)
2. [Visão geral da arquitetura](#2-visão-geral-da-arquitetura)
3. [Estrutura de pastas](#3-estrutura-de-pastas)
4. [Modelo de classes](#4-modelo-de-classes)
5. [Como um pedido percorre o sistema](#5-como-um-pedido-percorre-o-sistema)
6. [Tratamento de erros](#6-tratamento-de-erros)
7. [Os dados (JSON)](#7-os-dados-json)
8. [Conceitos de POO e onde estão](#8-conceitos-de-poo-e-onde-estão)
9. [Como criar uma nova entidade (passo a passo)](#9-como-criar-uma-nova-entidade-passo-a-passo)
10. [Convenções do projeto](#10-convenções-do-projeto)
11. [Testes](#11-testes)
12. [Fluxo de trabalho com Git](#12-fluxo-de-trabalho-com-git)
13. [Armadilhas comuns](#13-armadilhas-comuns)
14. [Status do refatoramento](#14-status-do-refatoramento)

---

## 1. Como executar

Na raiz do projeto (só biblioteca padrão do Python, sem instalar nada):

```bash
python main.py
```

Rodar todos os testes:

```bash
python -m unittest discover -s tests -t .
```

---

## 2. Visão geral da arquitetura

O sistema é dividido em **camadas**. Cada camada só conhece a de baixo, e cada uma tem **uma responsabilidade**.

```mermaid
flowchart TD
    U[Usuário no terminal] --> I["Interface<br/>Menu + Leitor"]
    I --> S["Serviços<br/>regras e orquestração"]
    S --> M["Models<br/>entidades com suas regras"]
    S --> R["Repositórios<br/>salvar e recuperar"]
    R --> A[ArmazenamentoJSON]
    A --> J[("Arquivos JSON<br/>src/dados/")]
```

| Camada | Pasta | Responsabilidade | O que **não** faz |
|---|---|---|---|
| Interface | `src/interface/` | Mostrar menus, ler `input()`, imprimir mensagens | Regra de negócio, acesso a arquivo |
| Serviços | `src/services/` | Orquestrar: validar existências, juntar repositórios, cascata | `print()`, `input()`, ler/gravar arquivo |
| Models | `src/models/` | Guardar dados e **proteger as próprias regras** (setters com `raise`) | Saber como são salvos |
| Repositórios | `src/repositories/` | Adicionar, listar, buscar, atualizar e remover | Decidir regras acadêmicas |
| Armazenamento | `src/repositories/armazenamento_json.py` | Ler e gravar JSON com segurança | Conhecer entidades |

**Regra de ouro para decidir onde escrever algo:**

- "`abc` não é um ID" → **Interface** (`Leitor`).
- "ME não pode passar de 2" → **Model** (setter da `Avaliacao`).
- "A disciplina 50 não existe" → **Serviço** (precisa consultar o repositório).
- "Gravar no arquivo" → **Repositório**.

### Como as peças são montadas

Nenhuma classe cria suas próprias dependências. Elas **recebem pelo `__init__`** (injeção de dependência), e quem monta tudo é a classe `Aplicacao`.

```mermaid
flowchart LR
    APP[Aplicacao] -->|cria| ARM[ArmazenamentoJSON]
    APP -->|cria| REPOS["Repositórios<br/>recebem ARM"]
    APP -->|cria| SERV["Serviços<br/>recebem repositórios"]
    APP -->|cria| MENUS["Menus<br/>recebem serviço"]
    APP -->|cria| MP[MenuPrincipal]
    MENUS --> MP
```

Vantagem: nos testes basta passar uma pasta temporária ou um repositório falso, sem mexer em arquivos reais.

---

## 3. Estrutura de pastas

As **pastas** têm nome em inglês (são nomes de padrões de arquitetura). Os **arquivos, classes, métodos e variáveis** estão em português, sem acentos.

```text
TASKUNI/
├── main.py                          # ponto de entrada
├── README.md
├── requirements.txt
├── docs/
│   └── REGRAS_NEGOCIO.md            # regras de cada entidade
├── src/
│   ├── excecoes.py                  # ErroDeNegocio
│   ├── aplicacao.py                 # monta e liga tudo (composition root)
│   │
│   ├── models/                      # entidades
│   │   ├── validacoes.py            # funções de validação compartilhadas
│   │   ├── entidade_base.py         # EntidadeBase (abstrata)
│   │   ├── atividade.py             # Atividade (abstrata): tipo + disciplina opcional
│   │   ├── disciplina.py
│   │   ├── conteudo.py
│   │   ├── avaliacao.py
│   │   ├── tarefa.py
│   │   ├── prioridade.py            # valor calculado (dataclass)
│   │   └── sessao_estudo.py
│   │
│   ├── repositories/                # persistência
│   │   ├── armazenamento_json.py
│   │   ├── repositorio.py           # Repositorio (abstrata)
│   │   ├── repo_disciplinas.py
│   │   ├── repo_conteudos.py
│   │   ├── repo_avaliacoes.py
│   │   ├── repo_tarefas.py
│   │   └── repo_sessoes.py
│   │
│   ├── services/                    # regras e orquestração
│   │   ├── servico_disciplinas.py
│   │   ├── servico_conteudos.py
│   │   ├── servico_avaliacoes.py
│   │   ├── servico_tarefas.py
│   │   └── servico_sessoes.py
│   │
│   ├── interface/                   # terminal
│   │   ├── leitor.py                # leitura de entradas e mensagens
│   │   ├── menu.py                  # Menu (abstrata)
│   │   ├── menu_principal.py
│   │   ├── menu_disciplinas.py
│   │   ├── menu_conteudos.py
│   │   ├── menu_avaliacoes.py
│   │   ├── menu_tarefas.py
│   │   └── menu_sessoes.py
│   │
│   └── dados/                       # JSONs gerados na execução (NÃO versionar)
│
└── tests/                           # espelha a estrutura de src/
    ├── ajudantes.py                 # classes falsas usadas só nos testes
    ├── models/
    ├── repositories/
    ├── services/
    └── interface/
```

---

## 4. Modelo de classes

Legenda: `-` = atributo protegido (`_nome`, por convenção do Python), `+` = público, `*` = abstrato.

### 4.1 Models (entidades)

```mermaid
classDiagram
    class EntidadeBase {
        <<abstract>>
        -_id
        +id
        +definir_id(novo_id)
        +para_dict()*
        +__eq__(outro)
    }
    class Disciplina {
        -_nome
        -_professor
        +nome
        +professor
        +__str__()
    }
    class Conteudo {
        -_disciplina_id
        -_titulo
        +titulo
        +__str__()
    }
    class Avaliacao {
        +ME_MAX = 2
        +PRINCIPAL_MAX = 8
        -_disciplina_id
        -_unidade
        -_me
        -_principal
        +nota_unidade
        +desvincular_disciplina()
    }
    class Atividade {
        <<abstract>>
        -_tipo
        -_disciplina_id
        +tipo
        +disciplina_id
        +desvincular_disciplina()
        +origem(nome_disciplina)
        +resumo(nome_disciplina)*
    }
    class Tarefa {
        -_titulo
        -_descricao
        -_prazo
        -_importancia
        -_status
        +concluir()
        +reabrir()
        +esta_atrasada(hoje)
        +dias_ate_prazo(hoje)
        +prioridade(hoje)
        +resumo(nome_disciplina, hoje)
    }
    class SessaoEstudo {
        -_assunto
        -_duracao_min
        -_data
        +resumo(nome_disciplina)
    }
    class Prioridade {
        <<dataclass frozen>>
        +importancia
        +urgencia
        +pontuacao
        +faixa
    }

    EntidadeBase <|-- Disciplina
    EntidadeBase <|-- Conteudo
    EntidadeBase <|-- Avaliacao
    EntidadeBase <|-- Atividade
    Atividade <|-- Tarefa
    Atividade <|-- SessaoEstudo
    Tarefa ..> Prioridade : calcula
```

**Por que assim:**

- **`EntidadeBase`**: tudo que tem `id` e é salvo em JSON. É abstrata porque não existe "entidade genérica".
- **`Atividade`**: `Tarefa` e `SessaoEstudo` compartilham *tipo* (acadêmica ou pessoal) e *disciplina opcional*, com a regra "pessoal não tem disciplina". Está em um só lugar.
- **`Prioridade`**: é só um conjunto de valores **calculados** (nunca salvo). Por isso é um `@dataclass` imutável (`frozen=True`).
- **Relacionamentos por ID**: `Conteudo`, `Avaliacao` e as atividades guardam `disciplina_id`, não o objeto `Disciplina`. O nome da disciplina não é duplicado.

### 4.2 Repositórios e serviços

```mermaid
classDiagram
    class Repositorio {
        <<abstract>>
        +listar()
        +buscar(id)
        +adicionar(entidade)
        +atualizar(entidade)
        +remover(id)
        #_nome_arquivo()*
        #_entidade_de(dados)*
    }
    class ArmazenamentoJSON {
        +carregar(nome)
        +gravar(nome, dados)
    }
    class RepoDisciplinas
    class RepoConteudos {
        +listar_por_disciplina(id)
        +remover_por_disciplina(id)
    }
    class RepoAvaliacoes {
        +desvincular_disciplina(id)
    }
    class RepoTarefas {
        +desvincular_disciplina(id)
    }
    class RepoSessoes {
        +desvincular_disciplina(id)
    }
    class ServicoDisciplinas
    class ServicoConteudos
    class ServicoAvaliacoes
    class ServicoTarefas
    class ServicoSessoes

    Repositorio <|-- RepoDisciplinas
    Repositorio <|-- RepoConteudos
    Repositorio <|-- RepoAvaliacoes
    Repositorio <|-- RepoTarefas
    Repositorio <|-- RepoSessoes
    Repositorio o-- ArmazenamentoJSON : recebe

    ServicoDisciplinas o-- RepoDisciplinas
    ServicoDisciplinas o-- RepoConteudos
    ServicoDisciplinas o-- RepoAvaliacoes
    ServicoDisciplinas o-- RepoTarefas
    ServicoDisciplinas o-- RepoSessoes
    ServicoConteudos o-- RepoConteudos
    ServicoConteudos o-- RepoDisciplinas
    ServicoAvaliacoes o-- RepoAvaliacoes
    ServicoAvaliacoes o-- RepoDisciplinas
    ServicoTarefas o-- RepoTarefas
    ServicoTarefas o-- RepoDisciplinas
    ServicoSessoes o-- RepoSessoes
    ServicoSessoes o-- RepoDisciplinas
```

- O CRUD (`adicionar`, `listar`, `buscar`, `atualizar`, `remover`) é escrito **uma vez só** em `Repositorio`. Cada filha só diz **qual é o arquivo** e **como transformar um dicionário em entidade**.
- Só `ServicoDisciplinas` conhece todos os repositórios, porque a **remoção em cascata** é responsabilidade dele.

### 4.3 Interface

```mermaid
classDiagram
    class Leitor {
        +ler_texto(pergunta)
        +ler_id(pergunta)
        +ler_minutos(pergunta)
        +ler_nota(pergunta)
        +escolher(pergunta, opcoes, permitir_vazio)
        +mostrar_ok(msg)
        +mostrar_aviso(msg)
        +mostrar_erro(msg)
    }
    class Menu {
        <<abstract>>
        +titulo*
        +opcoes()*
        +executar()
    }
    class MenuPrincipal
    class MenuDisciplinas
    class MenuConteudos
    class MenuAvaliacoes
    class MenuTarefas
    class MenuSessoes

    Menu <|-- MenuPrincipal
    Menu <|-- MenuDisciplinas
    Menu <|-- MenuConteudos
    Menu <|-- MenuAvaliacoes
    Menu <|-- MenuTarefas
    Menu <|-- MenuSessoes
    Menu o-- Leitor
```

`Menu.executar()` contém **o laço do menu uma única vez** (padrão *template method*): mostra as opções, lê a escolha, trata a opção `0`, a opção inválida e o `ErroDeNegocio`. Cada filha só define `titulo` e `opcoes()`.

---

## 5. Como um pedido percorre o sistema

Exemplo: o usuário remove uma disciplina (a **cascata**).

```mermaid
sequenceDiagram
    actor U as Usuário
    participant M as MenuDisciplinas
    participant S as ServicoDisciplinas
    participant RC as RepoConteudos
    participant RO as RepoAvaliacoes, RepoTarefas, RepoSessoes
    participant RD as RepoDisciplinas

    U->>M: opção Remover, ID 3
    M->>S: remover(3)
    S->>RD: buscar(3)
    RD-->>S: Disciplina
    S->>RC: remover_por_disciplina(3)
    Note over RC: conteúdos pertencem à disciplina, são apagados
    S->>RO: desvincular_disciplina(3)
    Note over RO: avaliações, tarefas e sessões são preservadas, com disciplina_id = None
    S->>RD: remover(3)
    S-->>M: concluído
    M-->>U: [OK] Disciplina removida com sucesso.
```

### Regra de cascata (decisão do projeto)

| Ao remover uma disciplina... | O que acontece |
|---|---|
| Conteúdos | **Apagados** (não existem sem disciplina) |
| Avaliações | **Preservadas**, `disciplina_id = None` (aparecem como "Disciplina removida") |
| Tarefas | **Preservadas**, `disciplina_id = None` |
| Sessões de estudo | **Preservadas**, `disciplina_id = None` |

Por que desvincular e não apagar o resto? O histórico de notas, tarefas e estudo é do estudante. Também evita um bug: como o próximo ID é `maior ID + 1`, apagar a disciplina de maior ID e criar outra reaproveitaria o número, e uma avaliação antiga passaria a "pertencer" à disciplina nova.

---

## 6. Tratamento de erros

As regras de negócio **lançam exceção**. Não devolvem tupla `(resultado, erros)` como na versão procedural.

```python
# no model ou no serviço
raise ErroDeNegocio("A nota da ME deve estar entre 0 e 2.")
```

```mermaid
flowchart LR
    A["Model ou Serviço<br/>raise ErroDeNegocio"] --> B["Menu.executar()<br/>try / except"]
    B --> C["Leitor.mostrar_erro<br/>[ERRO] mensagem"]
```

- **Quem lança:** models (setters) e serviços.
- **Quem captura:** apenas `Menu.executar()`. As ações dos menus **não** precisam de `try/except`.
- **Quem formata:** `Leitor.mostrar_erro`, que imprime `[ERRO] mensagem`.

### Padrão de mensagens

```text
[OK]    operação concluída
[AVISO] informação ou ausência de registros
[ERRO]  operação inválida ou não concluída
```

---

## 7. Os dados (JSON)

Os arquivos ficam em `src/dados/` e são gerados na execução. **Não são versionados** (`.gitignore`: `src/dados/*.json`).

Cada entidade define o formato no seu `para_dict()`:

| Arquivo | Campos |
|---|---|
| `disciplinas.json` | `id`, `nome`, `professor` |
| `conteudos.json` | `id`, `disciplina_id`, `titulo` |
| `avaliacoes.json` | `id`, `disciplina_id`, `unidade`, `me`, `principal` |
| `tarefas.json` | `id`, `tipo`, `disciplina_id`, `titulo`, `descricao`, `prazo`, `importancia`, `status` |
| `sessoes_estudo.json` | `id`, `tipo`, `disciplina_id`, `assunto`, `duracao_min`, `data` |

- **Datas** são guardadas como texto `AAAA-MM-DD` e viram `date` dentro das classes.
- **Valores derivados não são salvos:** prioridade, atraso, nota total da UP e média geral são calculados quando necessários.
- **`None`** em `disciplina_id` significa "sem disciplina" (não use `0` nem `""`).
- **Arquivo corrompido:** o `ArmazenamentoJSON` renomeia para `*.corrompido.json` e recomeça vazio, sem derrubar o sistema.
- **Gravação segura:** grava num arquivo temporário e troca no final, então uma falha no meio não destrói o arquivo anterior.

---

## 8. Conceitos de POO e onde estão

Os conceitos abaixo são os vistos em sala (material do prof. Fernando Trindade). Use esta tabela para **estudar e defender o projeto**.

| Conceito | Onde está |
|---|---|
| **Classe e objeto**, `__init__`, `self` | Todas as classes de `models/` |
| **`__str__`** | `Disciplina`, `Conteudo`, `Avaliacao` (substitui os antigos `_formatar` dos menus) |
| **Encapsulamento**: `_atributo`, `@property`, setter, `raise` | Todas as entidades. Os setters validam, então nenhum menu consegue gravar `ME = 50` |
| **Atributo de classe** | `Avaliacao.ME_MAX` e `Avaliacao.PRINCIPAL_MAX` (valem para todas as avaliações) |
| **Herança** e `super()` | `EntidadeBase` → todas as entidades. `Atividade` → `Tarefa` e `SessaoEstudo` |
| **Sobrescrita** | `resumo()` em `Tarefa` e `SessaoEstudo` |
| **Polimorfismo** | `Repositorio` chama `entidade.para_dict()` sem saber o tipo. `Menu.executar()` chama `opcoes()`. Uma lista de atividades responde `resumo()` de forma diferente |
| **Classe abstrata** (`ABC`, `@abstractmethod`) | `EntidadeBase`, `Atividade`, `Repositorio`, `Menu` |
| **"É um"** (herança) × **"tem um"** (composição) | `Tarefa` **é uma** `Atividade`. `Aplicacao` **tem** serviços. Serviço **tem** repositórios. `Menu` **tem** um `Leitor` |
| **`__eq__`** | `EntidadeBase`: duas entidades são iguais se forem da mesma classe e tiverem o mesmo `id` |
| **`@dataclass`** | `Prioridade` (`frozen=True`: imutável) |
| **`isinstance`** | `validacoes.py` (ex.: `bool` não vale como número) |

### Princípios de projeto aplicados

- **Responsabilidade única (SRP):** `Leitor` só lê e imprime, `Repositorio` só salva, `Servico` só orquestra, a entidade só guarda e protege seus dados.
- **Baixo acoplamento:** as dependências chegam pelo `__init__`, então cada classe é testável isoladamente.
- **Alta coesão:** cada arquivo trata de um assunto.

### O que **não** usamos, de propósito

- **`@classmethod` e `@staticmethod`:** não foram vistos em sala. Por isso as entidades têm só `para_dict()`, e o caminho inverso (dicionário para objeto) é feito pelo `_entidade_de` de cada repositório, chamando o construtor.
- **`__slots__`:** as entidades já protegem seus atributos com `_nome` e `@property`, então travar a lista de atributos traria pouco e arriscaria quebrar a leitura do JSON.

---

## 9. Como criar uma nova entidade (passo a passo)

Cada trilha tem **4 arquivos**. Use `Conteudo` como exemplo (é a mais simples).

**1. Model** (`src/models/conteudo.py`)

```python
class Conteudo(EntidadeBase):
    def __init__(self, id, disciplina_id, titulo):
        super().__init__(id)                # a mãe cuida do id
        ...
        self.titulo = titulo                # passa pelo setter, que valida

    @property
    def titulo(self):
        return self._titulo

    @titulo.setter
    def titulo(self, valor):
        self._titulo = texto_obrigatorio(valor, "O título do conteúdo é obrigatório.")

    def para_dict(self):                    # obrigatório (abstrato)
        return {"id": self.id, "disciplina_id": self.disciplina_id, "titulo": self.titulo}

    def __str__(self):
        return f"[{self.id}] {self.titulo}"
```

**2. Repositório** (`src/repositories/repo_conteudos.py`): só diz o arquivo e como criar a entidade.

```python
class RepoConteudos(Repositorio):
    def _nome_arquivo(self):
        return "conteudos"

    def _entidade_de(self, dados):
        return Conteudo(dados["id"], dados["disciplina_id"], dados["titulo"])
```

**3. Serviço** (`src/services/servico_conteudos.py`): recebe repositórios no `__init__` e lança `ErroDeNegocio`.

```python
class ServicoConteudos:
    def __init__(self, repo_conteudos, repo_disciplinas):
        self._repo_conteudos = repo_conteudos
        self._repo_disciplinas = repo_disciplinas

    def adicionar(self, disciplina_id, titulo):
        conteudo = Conteudo(None, disciplina_id, titulo)   # valida o formato
        if self._repo_disciplinas.buscar(disciplina_id) is None:
            raise ErroDeNegocio("Disciplina não encontrada.")
        return self._repo_conteudos.adicionar(conteudo)
```

**4. Menu** (`src/interface/menu_conteudos.py`): só `Leitor` e serviço.

```python
class MenuConteudos(Menu):
    titulo = "CONTEÚDOS"

    def __init__(self, servico, leitor=None):
        super().__init__(leitor)
        self._servico = servico

    def opcoes(self):
        return {"1": ("Adicionar", self.adicionar), "2": ("Listar", self.listar)}

    def adicionar(self):
        disciplina_id = self._leitor.ler_id("ID da disciplina: ")
        if disciplina_id is None:
            return
        titulo = self._leitor.ler_texto("Título do conteúdo: ")
        self._servico.adicionar(disciplina_id, titulo)     # erro? o Menu captura
        self._leitor.mostrar_ok("Conteúdo adicionado com sucesso.")
```

### Checklist antes de abrir o PR

- [ ] Atributos protegidos (`_nome`) com `@property`; regras nos setters
- [ ] `para_dict()` implementado e `__str__` ou `resumo()` no lugar do antigo `_formatar`
- [ ] Nenhum `print()` ou `input()` fora de `interface/`
- [ ] Nenhuma regra de negócio dentro do menu
- [ ] Erros com `raise ErroDeNegocio(...)`
- [ ] Testes da trilha passando (`python -m unittest discover -s tests -t .`)
- [ ] Não editou arquivo de outra trilha

---

## 10. Convenções do projeto

### Nomenclatura

| O quê | Idioma | Exemplo |
|---|---|---|
| Pastas | Inglês | `models/`, `services/`, `repositories/` |
| Arquivos, classes, métodos, atributos, variáveis | Português | `sessao_estudo.py`, `SessaoEstudo`, `duracao_min` |
| Palavras da linguagem | Inglês (inevitável) | `class`, `raise`, `__init__`, `property` |

- **Sem acentos e sem `ç`** em nomes de arquivo, pasta e identificadores (`importancia`, `excecoes.py`). Textos mostrados ao usuário podem ter acento.
- Classes em `PascalCase`, funções e variáveis em `snake_case`, constantes em `MAIUSCULAS`.
- Atributos internos começam com `_`. Métodos internos também (`_carregar`).

### Nomes de arquivo por camada

| Camada | Padrão | Exemplo |
|---|---|---|
| Model | `<entidade>.py` | `conteudo.py` |
| Repositório | `repo_<plural>.py` | `repo_conteudos.py` |
| Serviço | `servico_<plural>.py` | `servico_conteudos.py` |
| Menu | `menu_<plural>.py` | `menu_conteudos.py` |
| Teste | `test_<arquivo>.py` | `test_conteudo.py` |

### Métodos padrão de serviço

`adicionar`, `listar`, `buscar`, `atualizar`, `remover`. Variações de domínio são bem-vindas (`registrar`, `concluir`, `media_geral`). Serviços devolvem **entidades** e lançam `ErroDeNegocio`. Para mostrar o nome de uma disciplina, o serviço oferece `nome_disciplina(id)`, e o menu não acessa repositório.

### Menus

```python
def opcoes(self):
    return {"1": ("Adicionar", self.adicionar), "2": ("Listar", self.listar)}
```

A opção `0` (Voltar) é automática. Para o menu principal: `ROTULO_SAIDA = "Sair"` e `SEPARADOR = "="`.

---

## 11. Testes

Usamos `unittest` (biblioteca padrão).

```bash
python -m unittest discover -s tests -t .                  # tudo
python -m unittest tests.models.test_tarefa -v             # um arquivo
```

- A pasta `tests/` **espelha** `src/` (`src/models/tarefa.py` → `tests/models/test_tarefa.py`).
- Testes de repositório usam **pasta temporária** (`tempfile.TemporaryDirectory`) e nunca mexem em `src/dados/`.
- Testes de serviço usam **repositórios falsos** só com o que o serviço precisa.
- Testes de menu simulam o teclado com `unittest.mock.patch("builtins.input")`.
- `tests/ajudantes.py` guarda classes falsas usadas só nos testes (não vão para `src/`).
- **Não altere um teste para ele passar.** Se achar que o teste está errado, avise o grupo.
- Os testes funcionam como **contrato**: cada integrante vê exatamente quais métodos e erros sua classe precisa ter.

---

## 12. Fluxo de trabalho com Git

### Branches

| Branch | Uso |
|---|---|
| `main` | Versão estável/final. **Ninguém abre PR para ela** até a entrega |
| `develop` | Branch de integração. **Todo PR tem base `develop`** |
| `feature/<trilha>` | Trabalho de cada pessoa, criada a partir da `develop` |

Exemplos de nomes: `feature/disciplinas`, `feature/avaliacoes`, `feature/tarefas`, `feature/sessoes`, `feature/conteudos`, `feature/aplicacao`, `feature/docs`.

### Rotina

```bash
git switch develop
git pull origin develop
git switch -c feature/nome-da-trilha      # o -c cria a branch

# ... trabalhar, rodar os testes ...

git add <arquivos da sua trilha>
git commit -m "feat: adiciona classe Disciplina"
git push -u origin feature/nome-da-trilha
```

Depois, abra o PR no GitHub com **base: `develop`** (confira antes de criar, o GitHub às vezes sugere a `main`).

### Regras

- Cada pessoa edita **só os arquivos da sua trilha**, para evitar conflito.
- Faça `git pull origin develop` **antes de começar** e sempre que alguém mergear algo de que você depende.
- Faça PRs pequenos e frequentes, e peça revisão a outro integrante.
- Se o Windows avisar `LF will be replaced by CRLF`, é normal. Para silenciar: `git config core.autocrlf true`.

### Commits

```text
feat:     nova funcionalidade        feat: adiciona classe Disciplina
fix:      correção                   fix: corrige validacao de data futura
refactor: reorganização              refactor: move _formatar para __str__
test:     testes                     test: adiciona testes de RepoConteudos
docs:     documentação               docs: atualiza README
chore:    manutenção                 chore: adiciona __init__ dos pacotes
```

Mensagens no imperativo e curtas. Sem acentos no título do commit, para evitar problemas de codificação no terminal do Windows.

---

## 13. Armadilhas comuns

| Armadilha | Como evitar |
|---|---|
| Esquecer o `super().__init__(id)` na entidade | Sem ele, `self._id` não existe e dá `AttributeError` (slide do `super()` esquecido) |
| Atribuir `self._nome = nome` no `__init__` e pular a validação | Use `self.nome = nome`, que passa pelo **setter** |
| Lista no corpo da classe (`alunos = []`) | Seria compartilhada entre objetos. Crie no `__init__` com `self` |
| `assertEqual(a, b)` em entidades | `__eq__` compara **só o id**. Compare `a.para_dict() == b.para_dict()` |
| Colocar regra de negócio no menu | Menu só coleta e mostra. A regra vai para model ou serviço |
| `print()` ou `input()` fora de `interface/` | Use o `Leitor` |
| `try/except ErroDeNegocio` nas ações do menu | Não precisa: `Menu.executar()` já captura |
| Reaproveitamento de ID | O próximo ID é `maior + 1`. Por isso removemos disciplina **desvinculando** os registros |
| `bool` como número | `isinstance(True, int)` é `True`. As validações excluem `bool` explicitamente |
| Usar `@classmethod` ou `@staticmethod` | Não foram vistos em sala. Use função do módulo ou método comum |
| Nomes com acento | Evite em arquivos e identificadores |
| Abrir PR para a `main` | Base é sempre `develop` |

---

## 14. Status do refatoramento

Atualize esta tabela ao terminar cada trilha.

| Trilha | Responsável | Model | Repositório | Serviço | Menu |
|---|---|---|---|---|---|
| Base (`EntidadeBase`, `Atividade`, `Repositorio`, `ArmazenamentoJSON`, `Leitor`, `Menu`) | Pessoa 1 | [x] | [x] | n/a | [x] |
| Conteúdos | Pessoa 1 | [x] | [x] | [x] | [x] |
| Disciplinas + cascata | Pessoa 2 | [X] | [x] | [X] | [X] |
| Avaliações | Pessoa 3 | [x] | [x] | [x] | [x] |
| Tarefas + Prioridade | Pessoa 4 | [x] | [x] | [x] | [x] |
| Sessões de estudo | Pessoa 5 | [x] | [x] | [x] | [x] |
| `Aplicacao`, `MenuPrincipal`, `main.py` | Pessoa 1 | n/a | n/a | n/a | [x] |
| Teste de integração | Pessoa 5 | | | | [x] |
| Documentação (README e REGRAS_NEGOCIO) | Pessoa 3 | | | | [x] |

---

## Licença

MIT. Veja o arquivo `LICENSE`.
