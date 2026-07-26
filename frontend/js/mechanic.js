

async function loadMechanicJobsByEmail(mechanicEmail) {
  const tbody = document.querySelector("#mechanicJobsTable tbody");

  if (!tbody) return;

  if (!mechanicEmail) {
    alert("Mechanic email not found");
    return;
  }

  try {
    const response = await fetch(`${API_BASE}/api/mechanic/bookings/${encodeURIComponent(mechanicEmail)}`);
    const data = await response.json();

    tbody.innerHTML = "";

    if (!data.success || !data.bookings || data.bookings.length === 0) {
      tbody.innerHTML = `<tr><td colspan="8">No assigned jobs found</td></tr>`;
      return;
    }

    data.bookings.forEach((booking) => {
      const row = `
        <tr>
          <td>${booking.id}</td>
          <td>${booking.customer_name || ""}</td>
          <td>${booking.service_type || ""}</td>
          <td>${booking.vehicle_type || ""}</td>
          <td>${booking.location || ""}</td>
          <td>${booking.issue_text || ""}</td>
          <td>
            <select id="job-status-${booking.id}">
              <option value="assigned" ${booking.status === "assigned" ? "selected" : ""}>Assigned</option>
              <option value="in_progress" ${booking.status === "in_progress" ? "selected" : ""}>In Progress</option>
              <option value="completed" ${booking.status === "completed" ? "selected" : ""}>Completed</option>
              <option value="cancelled" ${booking.status === "cancelled" ? "selected" : ""}>Cancelled</option>
            </select>
          </td>
          <td>
            <button onclick="updateMechanicJobStatus(${booking.id})">Save</button>
          </td>
        </tr>
      `;
      tbody.innerHTML += row;
    });
  } catch (error) {
    console.error("Failed to load mechanic jobs:", error);
    alert("Failed to load mechanic jobs");
  }
}

async function updateMechanicJobStatus(bookingId) {
  const statusEl = document.getElementById(`job-status-${bookingId}`);
  if (!statusEl) return;

  const status = statusEl.value;

  try {
    const response = await fetch(`${API_BASE}/api/mechanic/bookings/${bookingId}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ status })
    });

    const data = await response.json();
    alert(data.message);

    if (data.success) {
      const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
      if (user) loadMechanicJobsByEmail(user.email);
    }
  } catch (error) {
    console.error("Update mechanic job error:", error);
    alert("Failed to update job status");
  }
}