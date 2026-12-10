# Regras de Negócio — TASKUNI

Este documento registra as regras de negócio do sistema.

O objetivo é garantir que todos os integrantes compreendam o comportamento esperado de cada funcionalidade e não implementem regras diferentes para a mesma entidade.

Onde cada regra é aplicada está descrito na seção 11 e a arquitetura completa está no `README.md`.

---

# 1. Disciplinas

Uma disciplina representa uma matéria cadastrada pelo estudante.

## Dados principais

```text
id
nome
professor
```

## Regras

- o nome é obrigatório;
- não devem existir disciplinas duplicadas pelo nome (sem diferenciar maiúsculas e minúsculas);
- professor é opcional; texto em branco é tratado como "não informado" (`None`);
- o ID é gerado automaticamente;
- o usuário não escolhe o ID.

## Remoção (cascata)

Ao remover uma disciplina, os registros ligados a ela recebem tratamentos diferentes:

| Registro | O que acontece |
|---|---|
| Conteúdos | **Removidos**, pois não existem sem disciplina |
| Avaliações | **Preservadas**, com `disciplina_id = None` |
| Tarefas | **Preservadas**, com `disciplina_id = None` |
| Sessões de estudo | **Preservadas**, com `disciplina_id = None` |

Motivo: notas, tarefas e sessões fazem parte do histórico do estudante e não devem ser perdidas quando uma matéria sai da lista.

Os relacionamentos utilizam `disciplina_id`.

---

# 2. Conteúdos

Um conteúdo representa um assunto pertencente a uma disciplina.

## Dados

```text
id
disciplina_id
titulo
```

## Regras

- título obrigatório;
- disciplina obrigatória;
- a disciplina informada deve existir;
- a relação é armazenada através de `disciplina_id`;
- o conteúdo não muda de disciplina.

Um conteúdo não pode existir sem disciplina.

---

# 3. Tarefas

Uma tarefa representa uma obrigação acadêmica ou pessoal.

## Dados principais

```text
id
titulo
descricao
tipo
disciplina_id
prazo
importancia
status
```

## Tipos

```text
academica
pessoal
```

## Importância

```text
baixa
media
alta
```

## Status

```text
pendente
concluida
```

## Campos obrigatórios

- título;
- descrição;
- prazo válido;
- importância e status dentre os valores acima.

## Tarefa pessoal

Uma tarefa pessoal deve possuir:

```text
tipo = pessoal
disciplina_id = None
```

Ela não pode estar vinculada a disciplina.

## Tarefa acadêmica

Pode possuir:

```text
disciplina_id = None
```

ou:

```text
disciplina_id = ID de uma disciplina existente
```

O vínculo é opcional porque existem obrigações acadêmicas que não pertencem diretamente a uma matéria. Uma tarefa acadêmica também fica com `disciplina_id = None` quando sua disciplina é removida.

## Prazo

Formato:

```text
AAAA-MM-DD
```

Exemplo:

```text
2026-10-15
```

## Concluir e reabrir

- concluir uma tarefa que já está concluída é um erro;
- reabrir uma tarefa que já está pendente é um erro.

---

# 4. Prioridade das tarefas

A prioridade não é armazenada.

Ela é calculada usando importância e urgência.

## Importância

```text
baixa = 1
media = 2
alta  = 3
```

## Urgência

```text
atrasada       = 5
hoje/amanhã    = 4
até 3 dias     = 3
até 7 dias     = 2
mais de 7 dias = 1
```

## Cálculo

```text
pontuação = importância + urgência
```

## Faixa de atenção

```text
pontuação >= 6  ->  alta
pontuação >= 4  ->  média
caso contrário  ->  baixa
```

## Ordenação

Da maior pontuação para a menor. Em caso de empate, vem primeiro o prazo mais próximo e, persistindo o empate, o menor ID.

## Atraso

Uma tarefa só é considerada atrasada quando:

```text
status = pendente
```

e o prazo já passou. Uma tarefa com prazo hoje não está atrasada.

Tarefas concluídas não são classificadas como atrasadas e não têm prioridade.

## Tarefas próximas

Tarefas pendentes com prazo entre hoje e os próximos 7 dias, inclusive.

---

# 5. Avaliações

Cada disciplina pode possuir duas unidades:

```text
UP1
UP2
```

Cada unidade possui duas notas:

```text
ME
Principal
```

## ME

Intervalo:

```text
0 até 2
```

## Principal

Intervalo:

```text
0 até 8
```

Os limites são inclusivos. Valores não numéricos (inclusive `True` e `False`) são inválidos.

## Nota da unidade

```text
UP = ME + Principal
```

Exemplo:

```text
ME = 1.8
Principal = 6.5

UP = 8.3
```

## Média geral

Quando UP1 e UP2 existem:

```text
Média = (UP1 + UP2) / 2
```

Se faltar uma das unidades, a média não é calculada.

## Disciplina

- ao **registrar** uma avaliação, a disciplina é obrigatória e deve existir;
- depois do registro, a avaliação pode ficar **sem disciplina** (`disciplina_id = None`) se a disciplina for removida, e a nota é preservada;
- a unidade e a disciplina não podem ser alteradas em uma avaliação existente. Para corrigir, atualiza-se `ME` e `Principal`.

## Duplicidade

Uma disciplina pode possuir apenas:

```text
1 UP1
1 UP2
```

Para corrigir uma nota, o registro existente deve ser atualizado.

## Dados derivados

Não são armazenados:

```text
nota total da unidade
média geral
```

Esses valores são calculados quando necessários.

---

# 6. Sessões de estudo

Uma sessão representa um período de estudo já realizado.

## Dados principais

```text
id
tipo
disciplina_id
assunto
duracao_min
data
```

## Tipos

```text
academica
pessoal
```

## Sessão pessoal

```text
tipo = pessoal
disciplina_id = None
```

Sessão pessoal não pode possuir disciplina.

Exemplos:

```text
Inglês
Leitura
Programação pessoal
```

## Sessão acadêmica

Pode existir sem disciplina:

```text
tipo = academica
disciplina_id = None
```

ou vinculada:

```text
disciplina_id = ID válido
```

Também fica sem disciplina quando a disciplina é removida.

## Assunto

É obrigatório.

Não são aceitos:

```text
""
"   "
```

## Duração

É registrada em minutos.

A duração deve:

- ser inteira;
- ser maior que zero.

Exemplos:

```text
30
60
90
120
```

## Data

Formato:

```text
AAAA-MM-DD
```

A data:

- deve ser válida;
- é obrigatória;
- não pode estar no futuro.

Uma sessão representa estudo já realizado.

Planejamento futuro deve ser tratado por outra funcionalidade.

---

# 7. IDs

Os registros usam IDs numéricos positivos.

O próximo ID é calculado como:

```text
maior ID existente + 1
```

Se não houver dados:

```text
ID inicial = 1
```

IDs não devem ser alterados durante atualização.

## Reaproveitamento de IDs

Como o próximo ID é `maior ID + 1`, ao remover o registro de maior ID o número é reaproveitado pelo próximo cadastro.

Por isso, avaliações, tarefas e sessões **não mantêm** o `disciplina_id` de uma disciplina removida: ficam com `None`. Se mantivessem, um registro antigo passaria a pertencer à disciplina nova que recebesse o mesmo ID.

---

# 8. Relacionamentos

As entidades se relacionam através de IDs.

Exemplo:

```text
conteudo.disciplina_id
tarefa.disciplina_id
avaliacao.disciplina_id
sessao.disciplina_id
```

O nome da disciplina não é armazenado novamente nessas entidades.

Isso reduz duplicação. Quando é preciso mostrar o nome, o serviço consulta a disciplina pelo ID.

---

# 9. `None`

`None` representa ausência de valor.

Exemplo:

```text
disciplina_id = None
```

significa que nenhum vínculo foi definido.

Não deve ser substituído por:

```text
0
""
```

quando a intenção for ausência de relacionamento.

---

# 10. Erros

Quando uma regra é violada, o sistema lança `ErroDeNegocio` com uma mensagem legível.

- **quem lança:** as entidades (nos setters) e os serviços;
- **quem captura:** apenas `Menu.executar()`, que mostra `[ERRO] mensagem`;
- o sistema não devolve tuplas `(resultado, erros)`.

Padrão de mensagens exibidas ao usuário:

```text
[OK]    operação concluída
[AVISO] informação ou ausência de registros
[ERRO]  operação inválida ou não concluída
```

---

# 11. Onde cada regra é aplicada

A arquitetura tem camadas, e cada regra pertence a uma delas.

## Interface (`src/interface/`)

Apresenta menus, recebe a entrada, converte entradas simples, mostra mensagens e formata dados.

A interface não define regras acadêmicas.

Exemplo, só a interface identifica:

```text
"abc" não é ID
```

## Models (`src/models/`)

Guardam os dados e **protegem as próprias regras** nos setters.

Exemplos:

```text
ME não pode passar de 2
tarefa pessoal não pode possuir disciplina
data de sessão não pode ser futura
conteúdo precisa de disciplina
```

Essas regras não devem ficar apenas no menu.

## Serviços (`src/services/`)

Orquestram as operações e aplicam as regras que dependem de **outros registros**.

Exemplos:

```text
ID 50 não corresponde a nenhuma disciplina
já existe uma disciplina com esse nome
já existe UP1 para essa disciplina
remover disciplina afeta conteúdos, avaliações, tarefas e sessões
```

## Repositórios (`src/repositories/`)

Salvam e recuperam dados:

```text
adicionar
listar
buscar
atualizar
remover
```

Não decidem regras acadêmicas.

O `ArmazenamentoJSON` centraliza a leitura e a gravação dos arquivos, a criação da pasta e o tratamento de arquivo corrompido.

---

# 12. Dados armazenados e derivados

## Armazenados

Exemplos:

```text
prazo
importancia
status
ME
principal
duracao_min
data
```

## Derivados

Exemplos:

```text
prioridade
atraso
nota total da UP
média geral
```

Regra geral:

> Se um valor pode ser obtido com segurança a partir de outros dados armazenados, deve-se avaliar se realmente precisa ser persistido.

---

# 13. Convenções do projeto

## Pastas

```text
src/models/        entidades
src/repositories/  persistência
src/services/      regras e orquestração
src/interface/     terminal
src/dados/         arquivos JSON (não versionados)
tests/             espelha a estrutura de src/
```

## Nomenclatura

- pastas em inglês;
- arquivos, classes, métodos e variáveis em português, sem acentos e sem `ç`;
- palavras da linguagem permanecem em inglês (`class`, `raise`, `__init__`).

Detalhes e exemplos estão no `README.md`.

---

# 14. Regra para novas funcionalidades

Antes de implementar, perguntar:

1. Quais dados precisam ser armazenados?
2. Quais dados podem ser calculados?
3. Quais campos são obrigatórios?
4. Quais relacionamentos existem?
5. Quais entradas são inválidas?
6. Qual camada deve conter a regra (model, serviço ou interface)?
7. O menu está apenas coletando e apresentando informações?
8. O repositório está apenas salvando e recuperando dados?
9. O que acontece com este registro quando a disciplina é removida?

Isso ajuda a evitar mistura de responsabilidades.
