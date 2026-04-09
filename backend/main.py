import json
import os
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Fitness Ranks API")

# Setup CORS para el Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = "data.json"

RANKS = [
    "Madera", "Hierro", "Bronze", "Plata", 
    "Oro", "Diamante", "Esmeralda", "Radiante"
]

# Pesos base por rango para el Curl de Biceps
BASE_WEIGHTS = {
    "Madera": 5.0,
    "Hierro": 7.5,
    "Bronze": 10.0,
    "Plata": 12.5,
    "Oro": 15.0,
    "Diamante": 17.5,
    "Esmeralda": 20.0,
    "Radiante": 25.0
}

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def get_today_str():
    return datetime.now().strftime("%Y-%m-%d")

def reset_workout_if_needed(data):
    today = get_today_str()
    if data["workout_today"]["date"] != today:
        data["workout_today"]["date"] = today
        for s in data["workout_today"]["sets"]:
            s["completed"] = False
        save_data(data)
    return data

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/user")
def get_user():
    data = load_data()
    user = data.get("user", {})
    # Calcular IMC (BMI)
    h_m = user["height_cm"] / 100.0
    bmi = user["weight_kg"] / (h_m * h_m)
    user["bmi"] = round(bmi, 2)
    return user

class UserUpdate(BaseModel):
    height_cm: float
    weight_kg: float

@app.post("/user")
def update_user(user_in: UserUpdate):
    data = load_data()
    data["user"]["height_cm"] = user_in.height_cm
    data["user"]["weight_kg"] = user_in.weight_kg
    save_data(data)
    return {"message": "Usuario actualizado"}

@app.get("/workout/today")
def get_workout_today():
    data = load_data()
    data = reset_workout_if_needed(data)
    return data.get("workout_today", {})

@app.post("/workout/today/check/{set_id}")
def check_workout_set(set_id: int):
    data = load_data()
    data = reset_workout_if_needed(data)
    
    sets = data["workout_today"]["sets"]
    set_found = False
    for s in sets:
        if s["id"] == set_id:
            s["completed"] = True
            set_found = True
            break
            
    if not set_found:
        raise HTTPException(status_code=404, detail="Set no encontrado")
        
    # Verificar si todos están completados para ascender
    all_completed = all(s["completed"] for s in sets)
    message = "Set completado."
    
    if all_completed:
        current_rank = data["user"]["rank"]
        idx = RANKS.index(current_rank)
        if idx < len(RANKS) - 1:
            new_rank = RANKS[idx + 1]
            data["user"]["rank"] = new_rank
            message = f"¡Felicidades! Has completado tu rutina de hoy y ascendido a {new_rank}."
        else:
            message = "¡Felicidades! Has completado tu rutina (Rango Máximo alcanzado)."

    save_data(data)
    return {"message": message, "rank": data["user"]["rank"], "completed": all_completed}

@app.get("/workout/calculate-weight")
def calculate_weight():
    data = load_data()
    user = data["user"]
    h_m = user["height_cm"] / 100.0
    bmi = user["weight_kg"] / (h_m * h_m)
    
    base = BASE_WEIGHTS.get(user["rank"], 5.0)
    
    # Ajustar ligeramente por masa corporal
    # Si BMI > 25, añadimos un poco más de peso para el reto, si es muy bajo le restamos poco.
    modifier = 0
    if bmi > 25:
        modifier = 1.25
    elif bmi < 18.5:
        modifier = -1.25
        
    recommended_weight = base + modifier
    if recommended_weight < 2.5:
        recommended_weight = 2.5
        
    return {
        "exercise": "Curl de Biceps",
        "recommended_weight_kg": recommended_weight,
        "bmi": round(bmi, 2),
        "rank": user["rank"]
    }
