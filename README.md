# Gerenciador de Projetos — Streamlit

Este é um gerenciador de projetos desenvolvido em **Python + Streamlit**, com foco em organização visual, acompanhamento de progresso e facilidade de uso.  
Com ele é possível criar projetos, etapas, atividades, acompanhar o status em um **Kanban**, visualizar a linha do tempo em um **Gráfico de Gantt** e salvar tudo localmente em JSON.

---

## Funcionalidades

### ✔ Controle completo de Projetos
- Criar novos projetos com datas de início e fim.
- Armazenamento automático em `data/projects.json`.

### ✔ Etapas e Atividades
- Cada projeto possui etapas.
- Cada etapa contém atividades com:
  - Nome
  - Descrição
  - Status (`A Fazer`, `Fazendo`, `Concluído`)
  - Datas de início e fim
  - Percentual calculado automaticamente

### ✔ Kanban Interativo
- Colunas: **A Fazer**, **Fazendo**, **Concluído**
- Basta **arrastar e soltar** para atualizar o status.
- Percentuais de etapas e projetos são recalculados em tempo real.

### ✔ Gantt Chart (Timeline)
- Visualiza todas as atividades do projeto em uma linha do tempo.
- Construído com **Plotly**.

### ✔ Persistência em JSON
Todos os dados ficam salvos em:

data/projects.json

Assim nada é perdido quando o app é fechado.

---

## Tecnologias Utilizadas

- **Python 3.10+**
- **Streamlit**
- **Plotly**
- **Pandas**
- **streamlit-sortables**
- **JSON** para persistência local

---

## Estrutura do Projeto

/projeto
│── app.py
│── requirements.txt
│── README.md
│── data/
│ └── projects.json


---

## Instalação

pip install -r requirements.txt

Execute o sistema:

streamlit run app.py

Como usar

Abra o navegador no link gerado pelo Streamlit.

No menu lateral:

selecione um projeto ou crie um novo.

Adicione etapas e atividades.

Arraste as atividades no Kanban para mudar o status.

Veja o progresso geral e o gráfico de Gantt automaticamente.

Persistência dos Dados

O arquivo projects.json é criado automaticamente e contém todos os projetos, etapas e atividades.
Caso deseje “zerar” o sistema, basta apagar esse arquivo.

Melhorias Futuras (roadmap pessoal)

Edição e exclusão de etapas

Interface mais moderna com cards

Banco de dados SQLite

API para integrações externas

Versão para Flask ou FastAPI

Modo colaborativo multiusuário

Licença

Este projeto é de uso livre para estudos e evolução pessoal.