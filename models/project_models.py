from pydantic import BaseModel
from datetime import date
from typing import List


class Activity(BaseModel):
    id: int
    name: str
    status: str = "To Do"
    start_date: date | None = None
    end_date: date | None = None


class Step(BaseModel):
    id: int
    name: str
    start_date: date
    end_date: date
    activities: List[Activity] = []


class Project(BaseModel):
    id: int
    name: str
    start_date: date
    end_date: date
    steps: List[Step] = []

    def recalc_dates(self):
        """Atualiza a data final do projeto conforme suas etapas."""
        if not self.steps:
            return
        self.start_date = min(step.start_date for step in self.steps)
        self.end_date = max(step.end_date for step in self.steps)
