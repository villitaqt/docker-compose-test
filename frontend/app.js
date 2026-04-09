const API_URL = "http://localhost:8080";

document.addEventListener("DOMContentLoaded", () => {
    fetchProfile();
    fetchWorkout();
});

// Toast Logic
function showToast(message) {
    const toast = document.getElementById("toast");
    const toastMsg = document.getElementById("toast-msg");
    toastMsg.textContent = message;

    toast.classList.remove("hidden");
    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, 3500);
}

async function fetchProfile() {
    try {
        const userRes = await fetch(`${API_URL}/user`);
        const user = await userRes.json();

        document.getElementById("user-rank").textContent = user.rank;
        document.getElementById("user-bmi").textContent = user.bmi;

        const weightRes = await fetch(`${API_URL}/workout/calculate-weight`);
        const weightInfo = await weightRes.json();

        document.getElementById("recommended-weight").textContent = `${weightInfo.recommended_weight_kg} kg`;
    } catch (e) {
        console.error("Error cargando perfil", e);
    }
}

async function fetchWorkout() {
    try {
        const res = await fetch(`${API_URL}/workout/today`);
        const workout = await res.json();

        if (!workout.sets) return;

        document.getElementById("workout-date").textContent = workout.date;
        document.getElementById("exercise-name").textContent = workout.exercise || "Curl de Biceps";

        renderSets(workout.sets);
    } catch (e) {
        console.error("Error cargando rutina", e);
    }
}

function renderSets(sets) {
    const container = document.getElementById("sets-container");
    container.innerHTML = "";

    sets.forEach(set => {
        const el = document.createElement("div");
        el.className = `set-item ${set.completed ? "completed" : ""}`;
        el.dataset.id = set.id;

        el.innerHTML = `
            <span class="set-info">Serie ${set.id}: ${set.reps} Reps</span>
            <div class="set-checkbox">
                <svg viewBox="0 0 24 24">
                    <polyline points="20 6 9 17 4 12"></polyline>
                </svg>
            </div>
        `;

        if (!set.completed) {
            el.addEventListener("click", () => handleCheck(set.id, el));
        }

        container.appendChild(el);
    });
}

async function handleCheck(setId, element) {
    // Optimistic UI update
    element.classList.add("completed");

    try {
        const res = await fetch(`${API_URL}/workout/today/check/${setId}`, {
            method: 'POST'
        });

        const data = await res.json();
        showToast(data.message);

        if (data.completed) {
            // Refrescar el perfil porque podría haber subido de rango
            fetchProfile();
        }
    } catch (e) {
        console.error("Error marcando check", e);
        element.classList.remove("completed");
        showToast("Error de conexión");
    }
}
