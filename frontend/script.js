const API_BASE = "/api";

let patientId = localStorage.getItem("neuro_patient_id");
let currentEmotionQuestion = null;
let focusTimerInterval = null;
let focusSecondsLeft = 0;
let focusTotalMinutes = 0;

document.addEventListener("DOMContentLoaded", () => {
  setupTabs();
  document.getElementById("anxiety-slider").addEventListener("input", (e) => {
    document.getElementById("anxiety-value").textContent = e.target.value;
  });

  if (!patientId) {
    document.getElementById("onboarding").classList.remove("hidden");
  } else {
    document.getElementById("onboarding").classList.add("hidden");
    loadDashboard();
  }
});

// ---------- Onboarding ----------
async function createPatient() {
  const name = document.getElementById("onboard-name").value.trim();
  const focus = document.getElementById("onboard-focus").value;
  if (!name) {
    alert("Please enter a name to continue.");
    return;
  }

  const res = await fetch(`${API_BASE}/patients`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, condition_focus: focus }),
  });
  const patient = await res.json();

  patientId = patient.id;
  localStorage.setItem("neuro_patient_id", patientId);
  localStorage.setItem("neuro_patient_name", patient.name);

  document.getElementById("onboarding").classList.add("hidden");
  loadDashboard();
}

function loadDashboard() {
  document.getElementById("patient-name").textContent =
    localStorage.getItem("neuro_patient_name") || "friend";
  fetchEncouragement();
}

// ---------- Tabs ----------
function setupTabs() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.add("hidden"));

      btn.classList.add("active");
      document.getElementById(btn.dataset.tab).classList.remove("hidden");

      if (btn.dataset.tab === "emotion") loadEmotionQuestion();
      if (btn.dataset.tab === "progress") fetchProgress();
    });
  });
}

// ---------- Dashboard / Encouragement ----------
async function fetchEncouragement() {
  const res = await fetch(`${API_BASE}/encouragement`);
  const data = await res.json();
  document.getElementById("dashboard-cards").innerHTML =
    `<div class="card">${data.message}</div>`;
}

// ---------- Check-in ----------
async function submitCheckin() {
  const mood = document.getElementById("mood-select").value;
  const anxiety_level = parseInt(document.getElementById("anxiety-slider").value, 10);
  const sensory_overload = document.getElementById("sensory-checkbox").checked;

  const res = await fetch(`${API_BASE}/checkin`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ patient_id: Number(patientId), mood, anxiety_level, sensory_overload }),
  });
  const data = await res.json();

  const resultBox = document.getElementById("checkin-result");
  resultBox.textContent = data.message;
  resultBox.classList.remove("hidden");

  const breathingBox = document.getElementById("breathing-exercise");
  if (data.recommended_action === "play_breathing_game") {
    breathingBox.classList.remove("hidden");
  } else {
    breathingBox.classList.add("hidden");
    awardXp();
  }
}

// ---------- Task Coach ----------
async function getCoaching() {
  const task_name = document.getElementById("task-input").value.trim();
  if (!task_name) return;

  const res = await fetch(`${API_BASE}/coach`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ patient_id: Number(patientId), task_name, is_confused: true }),
  });
  const data = await res.json();

  const box = document.getElementById("coach-result");
  box.innerHTML = `<p>${data.ai_coach}</p><ul>${data.steps.map((s) => `<li>${s}</li>`).join("")}</ul>`;
  box.classList.remove("hidden");
  awardXp();
}

// ---------- Emotion Game ----------
async function loadEmotionQuestion() {
  const res = await fetch(`${API_BASE}/emotion-game/question`);
  currentEmotionQuestion = await res.json();

  document.getElementById("emoji-display").textContent = currentEmotionQuestion.emoji;
  document.getElementById("emotion-feedback").textContent = "";

  const optionsDiv = document.getElementById("emotion-options");
  optionsDiv.innerHTML = "";
  currentEmotionQuestion.options.forEach((opt) => {
    const btn = document.createElement("button");
    btn.textContent = opt;
    btn.className = "option-btn";
    btn.onclick = () => answerEmotion(opt);
    optionsDiv.appendChild(btn);
  });
}

async function answerEmotion(selected) {
  const res = await fetch(`${API_BASE}/emotion-game/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_id: Number(patientId),
      question_id: currentEmotionQuestion.question_id,
      selected_emotion: selected,
    }),
  });
  const data = await res.json();
  document.getElementById("emotion-feedback").textContent = data.message;
  if (data.correct) awardXp();
}

// ---------- Focus Timer ----------
async function startFocus() {
  const minutes = parseInt(document.getElementById("focus-minutes").value, 10);
  focusTotalMinutes = minutes;

  await fetch(`${API_BASE}/focus/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ patient_id: Number(patientId), focus_minutes: minutes }),
  });

  focusSecondsLeft = minutes * 60;
  updateTimerDisplay();
  document.getElementById("focus-complete-btn").classList.remove("hidden");

  clearInterval(focusTimerInterval);
  focusTimerInterval = setInterval(() => {
    focusSecondsLeft -= 1;
    updateTimerDisplay();
    if (focusSecondsLeft <= 0) {
      clearInterval(focusTimerInterval);
      stopFocus(true);
    }
  }, 1000);
}

function updateTimerDisplay() {
  const m = Math.floor(focusSecondsLeft / 60).toString().padStart(2, "0");
  const s = (focusSecondsLeft % 60).toString().padStart(2, "0");
  document.getElementById("timer-display").textContent = `${m}:${s}`;
}

async function stopFocus(completed) {
  clearInterval(focusTimerInterval);
  const actualMinutes = Math.max(focusTotalMinutes - Math.floor(focusSecondsLeft / 60), 1);

  const res = await fetch(`${API_BASE}/focus/complete`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ patient_id: Number(patientId), completed, actual_minutes: actualMinutes }),
  });
  const data = await res.json();

  document.getElementById("focus-complete-btn").classList.add("hidden");
  document.getElementById("timer-display").textContent = data.message;
  if (completed) awardXp();
}

// ---------- Social Story ----------
async function getSocialStory() {
  const situation = document.getElementById("situation-input").value.trim();
  if (!situation) return;

  const res = await fetch(`${API_BASE}/social-story`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ patient_id: Number(patientId), situation }),
  });
  const data = await res.json();

  const box = document.getElementById("story-result");
  box.textContent = data.story;
  box.classList.remove("hidden");
  awardXp();
}

// ---------- Progress ----------
async function fetchProgress() {
  const box = document.getElementById("progress-display");
  const res = await fetch(`${API_BASE}/progress/${patientId}`);

  if (res.status === 404) {
    box.innerHTML = "<p>Complete an activity to start earning XP!</p>";
    return;
  }

  const data = await res.json();
  box.innerHTML = `
    <div class="card">
      <p><strong>Level ${data.level}</strong> · ${data.xp} XP</p>
      <p>🔥 ${data.streak_days}-day streak</p>
      <p>Badges: ${data.badges.length ? data.badges.join(", ") : "None yet — keep going!"}</p>
    </div>
  `;
}

async function awardXp() {
  await fetch(`${API_BASE}/progress/${patientId}/award`, { method: "POST" });
}