import streamlit as st
from datetime import date, datetime
import json, os
import pandas as pd
import plotly.express as px
from streamlit_sortables import sort_items

DATA_FILE = "data/projects.json"

# ------------------------
# Helpers de persistência
# ------------------------
def ensure_data_path():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2, ensure_ascii=False)

def load_data():
    ensure_data_path()
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ------------------------
# Utilidades de id
# ------------------------
def next_project_id(data):
    if not data: return 1
    return max(p["id"] for p in data)+1

def next_stage_id(project):
    if not project["stages"]: return 1
    return max(s["id"] for s in project["stages"])+1

def next_activity_id(stage):
    if not stage["activities"]: return 1
    return max(a["id"] for a in stage["activities"])+1

# ------------------------
# Regras de negócio
# ------------------------
STATUS_TO_PERCENT = {"A Fazer": 0, "Fazendo": 50, "Concluído": 100}

def recompute_stage_percent(stage):
    acts = stage["activities"]
    if not acts:
        stage["percent"] = 0
        return 0
    avg = sum(a.get("percent",0) for a in acts) / len(acts)
    stage["percent"] = round(avg,1)
    return stage["percent"]

def recompute_project_percent(project):
    sts = project["stages"]
    if not sts:
        project["percent"] = 0
        return 0
    avg = sum(recompute_stage_percent(s) for s in sts) / len(sts)
    project["percent"] = round(avg,1)
    return project["percent"]

def recompute_all(data):
    for p in data:
        recompute_project_percent(p)

# ------------------------
# UI Helpers
# ------------------------
def iso(d):
    if isinstance(d, str): return d
    if isinstance(d, date): return d.isoformat()
    if isinstance(d, datetime): return d.date().isoformat()
    return None

def parse_date(s):
    if not s: return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except:
        return None

# ------------------------
# App Start
# ------------------------
st.set_page_config(page_title="Gerenciador Projetos", layout="wide")
st.title("🗂️ Gerenciador de Projetos")

data = load_data()
recompute_all(data)

# ------------------------
# Sidebar: seleção e criação de projetos
# ------------------------
with st.sidebar:
    st.header("Projetos")
    proj_names = {p["id"]: f'{p["name"]} (ID:{p["id"]})' for p in data}
    selected_id = st.selectbox(
        "Selecionar projeto",
        options=[None]+list(proj_names.keys()),
        format_func=lambda x: "-- Novo Projeto --" if x is None else proj_names[x]
    )

    # Formulário para novo projeto
    if selected_id is None:
        with st.form("new_project_form"):
            st.write("➕ Criar novo projeto")
            pname = st.text_input("Nome do projeto")
            pstart = st.date_input("Data início", value=date.today())
            pend = st.date_input("Data fim", value=date.today())
            add_project = st.form_submit_button("Criar projeto")
            if add_project:
                if pname.strip() == "":
                    st.warning("O nome do projeto não pode ser vazio")
                else:
                    new_proj = {
                        "id": next_project_id(data),
                        "name": pname.strip(),
                        "start": iso(pstart),
                        "end": iso(pend),
                        "percent": 0,
                        "stages": []
                    }
                    data.append(new_proj)
                    save_data(data)
                    st.success(f"Projeto '{pname.strip()}' criado!")
                    st.experimental_rerun()

if selected_id is None:
    st.stop()

project = next(p for p in data if p["id"]==selected_id)
st.header(f'Projeto: {project["name"]} ({project["percent"]}%)')

# ---------- Etapas + Atividades ----------
st.subheader("Etapas")
stages_sorted = sorted(project["stages"], key=lambda s: s.get("position", s["id"]))

for s in stages_sorted:
    with st.expander(f'{s["name"]} — {s.get("percent",0)}%'):
        for a in s["activities"]:
            # Mostra a atividade
            cols = st.columns([3,2,1])
            cols[0].markdown(f'**{a["name"]}**')
            cols[1].markdown(f'Status: {a["status"]} — {a.get("start","")} → {a.get("end","")}')
            edit_btn_key = f"edit_act_{project['id']}_{s['id']}_{a['id']}"
            if cols[2].button("Editar", key=edit_btn_key):
                form_key = f"form_act_{project['id']}_{s['id']}_{a['id']}"
                st.session_state[form_key] = True

            form_key = f"form_act_{project['id']}_{s['id']}_{a['id']}"
            if st.session_state.get(form_key, False):
                with st.form(form_key):
                    t = st.text_input("Nome", value=a["name"])
                    d = st.text_area("Descrição", value=a.get("desc",""))
                    sd = st.date_input("Início", value=parse_date(a.get("start")) or date.today())
                    ed = st.date_input("Fim", value=parse_date(a.get("end")) or date.today())
                    st_status = st.selectbox(
                        "Status", ["A Fazer","Fazendo","Concluído"],
                        index=["A Fazer","Fazendo","Concluído"].index(a.get("status","A Fazer"))
                    )
                    submitted = st.form_submit_button("Salvar")
                    if submitted:
                        a["name"] = t.strip()
                        a["desc"] = d.strip()
                        a["start"] = iso(sd)
                        a["end"] = iso(ed)
                        a["status"] = st_status
                        a["percent"] = STATUS_TO_PERCENT.get(st_status,0)
                        save_data(data)
                        recompute_all(data)
                        st.success("Atividade atualizada")
                        st.session_state[form_key] = False
                        st.rerun()

        # Nova atividade
        new_form_key = f"new_act_{s['id']}"
        with st.form(new_form_key):
            st.write("➕ Nova atividade")
            an = st.text_input("Nome da atividade", key=f"an_{s['id']}")
            ad = st.text_area("Descrição", key=f"ad_{s['id']}")
            astart = st.date_input("Início", value=date.today(), key=f"ast_{s['id']}")
            aend = st.date_input("Fim", value=date.today(), key=f"aend_{s['id']}")
            astatus = st.selectbox("Status", ["A Fazer","Fazendo","Concluído"], key=f"astatus_{s['id']}")
            addb = st.form_submit_button("Adicionar")
            if addb:
                act = {
                    "id": next_activity_id(s),
                    "name": an.strip(),
                    "desc": ad.strip(),
                    "start": iso(astart),
                    "end": iso(aend),
                    "status": astatus,
                    "percent": STATUS_TO_PERCENT.get(astatus,0)
                }
                s["activities"].append(act)
                save_data(data)
                recompute_all(data)
                st.success("Atividade criada")
                st.rerun()

# ---------- Kanban ----------
st.subheader("Kanban do projeto (arraste dentro de cada coluna)")
kanban_cols = ["A Fazer", "Fazendo", "Concluído"]
kanban_data = {col: [] for col in kanban_cols}
activity_map = {}

for s in project["stages"]:
    for a in s["activities"]:
        lbl = f'{a["name"]} — {s["name"]}'
        kanban_data[a["status"]].append(lbl)
        activity_map[lbl] = (s["id"], a["id"])

changed = False
for col in kanban_cols:
    st.markdown(f"**{col}**")
    items = kanban_data[col]
    sorted_items = sort_items(items, key=f"kanban_{project['id']}_{col}")
    kanban_data[col] = sorted_items
    for lbl in sorted_items:
        sid, aid = activity_map[lbl]
        stage_obj = next(s for s in project["stages"] if s["id"]==sid)
        act_obj = next(a for a in stage_obj["activities"] if a["id"]==aid)
        new_percent = STATUS_TO_PERCENT.get(col, 0)
        if act_obj["status"] != col or act_obj.get("percent",0) != new_percent:
            act_obj["status"] = col
            act_obj["percent"] = new_percent
            changed = True

if changed:
    recompute_all(data)
    save_data(data)
    st.success("Kanban atualizado")
    st.rerun()

# ---------- Gantt ----------
st.markdown("---")
st.subheader("Gantt do projeto")
rows=[]
for s in project["stages"]:
    for a in s["activities"]:
        rows.append({
            "Task": f'{s["name"]} — {a["name"]}',
            "Start": a.get("start") or project["start"],
            "Finish": a.get("end") or project["end"],
            "Status": a.get("status","A Fazer")
        })

if rows:
    df = pd.DataFrame(rows)
    df["Start"]=pd.to_datetime(df["Start"])
    df["Finish"]=pd.to_datetime(df["Finish"])
    fig = px.timeline(df, x_start="Start", x_end="Finish", y="Task", color="Status")
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Sem atividades para Gantt.")
