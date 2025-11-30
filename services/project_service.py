import pandas as pd
from models.project_models import Project, Step, Activity
from datetime import date

# Simulação de um banco em memória
db_projects: dict[int, Project] = {}


def list_projects():
    return list(db_projects.values())


def create_project(name: str, start: date, end: date):
    new_id = len(db_projects) + 1
    project = Project(id=new_id, name=name, start_date=start, end_date=end, steps=[])
    db_projects[new_id] = project
    return project


def add_step(project_id: int, name: str, start: date, end: date):
    project = db_projects[project_id]
    step_id = len(project.steps) + 1
    step = Step(id=step_id, name=name, start_date=start, end_date=end, activities=[])
    project.steps.append(step)
    project.recalc_dates()
    return step


def add_activity(project_id: int, step_id: int, name: str):
    project = db_projects[project_id]
    step = next(s for s in project.steps if s.id == step_id)
    act_id = len(step.activities) + 1
    activity = Activity(id=act_id, name=name)
    step.activities.append(activity)
    return activity

def get_projects():
    """
    Retorna uma lista de projetos com suas etapas e atividades.
    Só para exemplo/demostração do dashboard.
    """
    return [
        {
            "id": 1,
            "name": "Projeto Alpha",
            "percent": 50,
            "stages": [
                {
                    "id": 1,
                    "name": "Planejamento",
                    "activities": [
                        {"id": 1, "name": "Definir escopo", "status": "Concluído", "start": "2025-01-01", "end": "2025-01-05", "percent": 100},
                        {"id": 2, "name": "Levantamento requisitos", "status": "Fazendo", "start": "2025-01-06", "end": "2025-01-10", "percent": 50},
                    ]
                },
                {
                    "id": 2,
                    "name": "Execução",
                    "activities": [
                        {"id": 3, "name": "Desenvolver módulo A", "status": "A Fazer", "start": "2025-02-01", "end": "2025-02-10", "percent": 0},
                        {"id": 4, "name": "Testes módulo A", "status": "A Fazer", "start": "2025-02-11", "end": "2025-02-15", "percent": 0},
                    ]
                }
            ]
        },
        {
            "id": 2,
            "name": "Projeto Beta",
            "percent": 30,
            "stages": [
                {
                    "id": 3,
                    "name": "Planejamento",
                    "activities": [
                        {"id": 5, "name": "Definir escopo Beta", "status": "Fazendo", "start": "2025-03-01", "end": "2025-03-05", "percent": 50},
                    ]
                }
            ]
        }
    ]
