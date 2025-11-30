import streamlit as st
import pandas as pd
from services.project_service import get_projects
import plotly.express as px

st.set_page_config(page_title="Dashboard de Projetos", layout="wide")
st.title("📊 Dashboard de Projetos")

# ----------------------------
# Carrega projetos
# ----------------------------
projects = get_projects()
if not projects:
    st.warning("Nenhum projeto encontrado!")
    st.stop()

project_names = [p["name"] for p in projects]
selected_project_name = st.selectbox("Selecione um projeto", project_names)
selected_project = next(p for p in projects if p["name"] == selected_project_name)

# ----------------------------
# Seleção de etapa
# ----------------------------
stage_names = ["Todas"] + [s["name"] for s in selected_project.get("stages", [])]
selected_stage_name = st.selectbox("Selecione uma etapa", stage_names)

# Filtra etapas
if selected_stage_name == "Todas":
    stages_to_show = selected_project.get("stages", [])
else:
    stages_to_show = [s for s in selected_project.get("stages", []) if s["name"] == selected_stage_name]

# ----------------------------
# Monta tabela de atividades
# ----------------------------
activities = []
for stage in stages_to_show:
    for act in stage.get("activities", []):
        activities.append({
            "stage_name": stage["name"],
            "activity_name": act.get("name"),
            "status": act.get("status", "Sem status"),
        })

if not activities:
    st.info("Nenhuma atividade encontrada para o projeto/etapa selecionada.")
    st.stop()

df_activities = pd.DataFrame(activities)

# ----------------------------
# Pizza de atividades por status
# ----------------------------
st.subheader("🍕 Atividades por Status")
fig_pie = px.pie(df_activities, names="status", title="Distribuição de Atividades por Status")
st.plotly_chart(fig_pie, use_container_width=True)

# ----------------------------
# Gráfico de colunas: atividades por etapa
# ----------------------------
st.subheader("📊 Atividades por Etapa")
df_counts = df_activities.groupby("stage_name").size().reset_index(name="quantidade")
fig_bar = px.bar(df_counts, x="stage_name", y="quantidade", text="quantidade", title="Atividades por Etapa")
fig_bar.update_layout(xaxis_title="Etapa", yaxis_title="Quantidade de Atividades")
st.plotly_chart(fig_bar, use_container_width=True)
