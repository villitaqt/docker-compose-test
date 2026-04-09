import requests
import sys

API_URL = "http://localhost:8000"

def show_status():
    try:
        user = requests.get(f"{API_URL}/user").json()
        print(f"--- PERFIL ---")
        print(f"Rango: {user['rank']}")
        print(f"Estatura: {user['height_cm']} cm | Peso: {user['weight_kg']} kg")
        print(f"IMC (BMI): {user.get('bmi', 'N/A')}\n")
        
        weight_info = requests.get(f"{API_URL}/workout/calculate-weight").json()
        print(f"--- RECOMENDACIÓN DE HOY ---")
        print(f"Ejercicio: {weight_info['exercise']}")
        print(f"Peso ideal por mancuerna: {weight_info['recommended_weight_kg']} kg\n")
        
        workout = requests.get(f"{API_URL}/workout/today").json()
        print(f"--- RUTINA: {workout['exercise']} ({workout['date']}) ---")
        for s in workout['sets']:
            status = "[X]" if s['completed'] else "[ ]"
            print(f"Set {s['id']}: {s['reps']} reps {status}")
            
    except Exception as e:
        print(f"Error conectando al backend: {e}")

def check_set(set_id):
    try:
        res = requests.post(f"{API_URL}/workout/today/check/{set_id}")
        if res.status_code == 200:
            data = res.json()
            print(f"✅ {data['message']}")
        else:
            print(f"Error: {res.json()}")
    except Exception as e:
        print(f"Error conectando al backend: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python cli.py status")
        print("Uso: python cli.py check <set_id>")
        sys.exit(1)
        
    command = sys.argv[1]
    
    if command == "status":
        show_status()
    elif command == "check" and len(sys.argv) == 3:
        set_id = int(sys.argv[2])
        check_set(set_id)
        show_status()
    else:
        print("Comando inválido.")
