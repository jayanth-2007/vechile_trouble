

async function loadAllBookings() {
  const tbody = document.querySelector("#adminBookingsTable tbody");

  if (!tbody) return;

  try {
    const response = await fetch(`${API_BASE}/api/admin/bookings`);
    const data = await response.json();

    tbody.innerHTML = "";

    if (!data.success || !data.bookings || data.bookings.length === 0) {
      tbody.innerHTML = `<tr><td colspan="11">No bookings found</td></tr>`;
      return;
    }

    data.bookings.forEach((booking) => {
      const row = `
        <tr>
          <td>${booking.id}</td>
          <td>${booking.customer_name || ""}</td>
          <td>${booking.customer_email || ""}</td>
          <td>${booking.service_type || ""}</td>
          <td>${booking.vehicle_type || ""}</td>
          <td>${booking.location || ""}</td>
          <td>${booking.issue_text || ""}</td>
          <td>
            <select id="status-${booking.id}">
              <option value="pending" ${booking.status === "pending" ? "selected" : ""}>Pending</option>
              <option value="assigned" ${booking.status === "assigned" ? "selected" : ""}>Assigned</option>
              <option value="in_progress" ${booking.status === "in_progress" ? "selected" : ""}>In Progress</option>
              <option value="completed" ${booking.status === "completed" ? "selected" : ""}>Completed</option>
              <option value="cancelled" ${booking.status === "cancelled" ? "selected" : ""}>Cancelled</option>
            </select>
          </td>
          <td>${booking.payment_status || ""}</td>
          <td>
            <input
              type="email"
              id="mechanic-${booking.id}"
              value="${booking.assigned_mechanic_email || ""}"
              placeholder="mechanic email"
            />
          </td>
          <td>
            <button onclick="updateBooking(${booking.id})">Save</button>
          </td>
        </tr>
      `;
      tbody.innerHTML += row;
    });
  } catch (error) {
    console.error("Load bookings error:", error);
    alert("Failed to load bookings");
  }
}

async function updateBooking(bookingId) {
  const statusEl = document.getElementById(`status-${bookingId}`);
  const mechanicEl = document.getElementById(`mechanic-${bookingId}`);

  if (!statusEl || !mechanicEl) {
    alert("Booking row not found");
    return;
  }

  const status = statusEl.value;
  const assignedMechanicEmail = mechanicEl.value.trim();

  try {
    const response = await fetch(`${API_BASE}/api/admin/bookings/${bookingId}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        status,
        assigned_mechanic_email: assignedMechanicEmail
      })
    });

    const data = await response.json();
    alert(data.message);

    if (data.success) {
      loadAllBookings();
    }
  } catch (error) {
    console.error("Update booking error:", error);
    alert("Failed to update booking");
  }
}

window.onload = function () {
  const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));

  if (!user || user.role !== "admin") {
    alert("Please login as admin");
    window.location.href = "login.html";
    return;
  }

  const adminWelcome = document.getElementById("adminWelcome");
  if (adminWelcome) {
    adminWelcome.innerText = `Welcome, ${user.name}`;
  }

  loadAllBookings();
};