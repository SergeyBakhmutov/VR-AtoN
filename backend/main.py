from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from backend.formulas.allard import calculate_allard_visibility

app = FastAPI(title="Distance Calculator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class InputData(BaseModel):
    I: float
    tau_mile: float
    L_phi: float
    is_flashing: bool = False  # Проблесковый огонь
    flash_duration: Optional[float] = None  # Длительность проблеска t, секунды

@app.post("/calculate")
def get_visibility(data: InputData):
    result = calculate_allard_visibility(
        data.I, 
        data.tau_mile, 
        data.L_phi,
        data.is_flashing,
        data.flash_duration
    )

    if result is None:
        raise HTTPException(status_code=400, detail="Invalid input")

    return result

# TODO: 1) перерисовать график
# 2) добавить логарифм шкалу по
# 3) сделать выпадающий список яркости фона -- ночь (0)


# TODO: 1) Разноцветные огни условием
# 2) Добавить расчет по мерцающим огням 3) сделать табличку как в тг

#TODO: нарисовать графики

