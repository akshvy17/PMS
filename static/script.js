async function refreshSlots() {
  const res = await fetch("/slots");
  const data = await res.json();

  document.getElementById("total").innerText = data.total;
  document.getElementById("occupied").innerText = data.occupied;
  document.getElementById("empty").innerText = data.empty;

  const grid = document.getElementById("slots-grid");
  grid.innerHTML = "";
  data.slots.forEach((s) => {
    const div = document.createElement("div");
    div.className = `slot-card ${s.status}`;
    div.innerHTML = `
      <div class="slot-num">#${s.slot_number}</div>
      ${
        s.status === "occupied"
          ? `<div class="plate">${s.plate}</div>
             <div class="model">${s.car_model || ""}</div>
             <div class="time">Parked at: ${s.parked_at}</div>`
          : `<div class="empty-label">Empty</div>`
      }
    `;
    grid.appendChild(div);
  });
}

document.getElementById("btn-park").addEventListener("click", async () => {
  const slot = document.getElementById("select-slot").value;
  const plate = document.getElementById("input-plate").value.trim();
  const model = document.getElementById("input-model").value.trim();

  if (!slot || !plate) {
    alert("Please enter slot and license plate!");
    return;
  }

  const res = await fetch("/park", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ slot_number: slot, plate, model }),
  });
  const data = await res.json();
  alert(data.message);
  refreshSlots();
});

document.getElementById("btn-remove").addEventListener("click", async () => {
  const slot = document.getElementById("remove-slot").value.trim();
  const plate = document.getElementById("remove-plate").value.trim();

  if (!slot && !plate) {
    alert("Enter either slot number or plate!");
    return;
  }

  const res = await fetch("/remove", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ slot_number: slot || null, plate: plate || null }),
  });
  const data = await res.json();
  alert(data.message);
  refreshSlots();
});

window.onload = refreshSlots;