
let revenueChartInstance = null;
let serviceChartInstance = null;

function formatIndianCurrency(value) {
    const amount = Number(value);
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(Number.isFinite(amount) ? amount : 0);
}

document.addEventListener("DOMContentLoaded", function () {
    const adminUser = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    if (!adminUser || adminUser.role !== "admin") return;

    // Load initial statistics
    loadAdminDashboardStats();
    loadAllBookingsList();
    loadMechanicsList();
    loadCustomersList();
    loadPackagesRateCards();
    loadPaymentsLedger();

    // Stats refresh
    document.querySelectorAll(".refresh-stats-btn").forEach(btn => {
        btn.onclick = loadAdminDashboardStats;
    });

    // Bookings refresh
    const refreshBookings = document.getElementById("refreshBookingsBtn");
    if (refreshBookings) refreshBookings.onclick = loadAllBookingsList;

    // Payments ledger refresh
    const refreshPayments = document.getElementById("refreshPaymentsBtn");
    if (refreshPayments) refreshPayments.onclick = loadPaymentsLedger;

    // Add/Edit Mechanic Form Submit
    const addMechForm = document.getElementById("addMechanicForm");
    if (addMechForm) {
        addMechForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const id = document.getElementById("editMechId").value;
            const name = document.getElementById("mechName").value.trim();
            const email = document.getElementById("mechEmail").value.trim();
            const password = document.getElementById("mechPass").value;
            const phone = document.getElementById("mechPhone").value.trim();
            const status = document.getElementById("mechStatus").value;

            const isEdit = id !== "";
            const url = isEdit 
                ? `${API_BASE}/api/admin/mechanics/${id}`
                : `${API_BASE}/api/admin/mechanics`;
            const method = isEdit ? "PUT" : "POST";
            
            const payload = isEdit 
                ? { name, phone, status }
                : { name, email, password, phone };

            try {
                const res = await fetch(url, {
                    method: method,
                    credentials: "include",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });
                const data = await res.json();
                
                if (data.success) {
                    showToast(data.message || "Mechanic profile saved successfully", "success");
                    resetMechanicForm();
                    loadMechanicsList();
                    loadAdminDashboardStats();
                } else {
                    showToast(data.message || "Failed to save profile", "danger");
                }
            } catch (err) {
                console.error(err);
                showToast("Connection to mechanic registry API failed", "danger");
            }
        });
    }

    // Cancel Mechanic Edit
    const cancelMechEdit = document.getElementById("cancelMechEditBtn");
    if (cancelMechEdit) {
        cancelMechEdit.onclick = resetMechanicForm;
    }

    // Update Service Pricing Form Submit
    const editPkgForm = document.getElementById("editPackageForm");
    if (editPkgForm) {
        editPkgForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const id = document.getElementById("editPkgId").value;
            const price = document.getElementById("editPkgPrice").value;
            const description = document.getElementById("editPkgDesc").value.trim();

            try {
                const res = await fetch(`${API_BASE}/api/admin/packages/${id}`, {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ price, description })
                });
                const data = await res.json();
                if (data.success) {
                    showToast("Service package pricing updated successfully!", "success");
                    
                    // Close Modal
                    const modalEl = document.getElementById("editPackageModal");
                    const modal = bootstrap.Modal.getInstance(modalEl);
                    if (modal) modal.hide();
                    
                    loadPackagesRateCards();
                } else {
                    showToast(data.message || "Failed to update package", "danger");
                }
            } catch (err) {
                console.error(err);
                showToast("Connection error", "danger");
            }
        });
    }
});

// Load analytical dashboard stats & charts
async function loadAdminDashboardStats() {
    try {
        const res = await fetch(`${API_BASE}/api/admin/stats`);
        const data = await res.json();
        
        if (data.success && data.stats) {
            const stats = data.stats;
            
            // Set Stat Cards
            document.getElementById("statTotalIncome").innerText = formatIndianCurrency(stats.total_income ?? stats.total_revenue);
            document.getElementById("statTodayBookings").innerText = stats.today_bookings;
            document.getElementById("statPendingJobs").innerText = stats.pending_jobs;
            document.getElementById("statMechanicsOnline").innerText = stats.mechanics_online;

            // Load charts
            renderRevenueChart(stats.charts.monthly_revenue);
            renderServiceChart(stats.charts.service_distribution);

            // Populate recent payments list
            const payList = document.getElementById("recentPaymentsList");
            payList.innerHTML = "";
            if (stats.recent.payments && stats.recent.payments.length > 0) {
                stats.recent.payments.forEach(pay => {
                    payList.innerHTML += `
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <div>
                                <h6 class="mb-0 fw-bold">${pay.customer_name}</h6>
                                <small class="text-muted text-uppercase">Receipt: ${(pay.razorpay_order_id || "N/A").substring(0, 10)}...</small>
                            </div>
                            <span class="badge bg-success">${formatIndianCurrency(pay.amount)}</span>
                        </div>
                    `;
                });
            } else {
                payList.innerHTML = '<p class="text-muted small">No payment logs found.</p>';
            }

            // Populate recent customer signups
            const custList = document.getElementById("recentCustomersList");
            custList.innerHTML = "";
            if (stats.recent.customers && stats.recent.customers.length > 0) {
                stats.recent.customers.forEach(cust => {
                    custList.innerHTML += `
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <div>
                                <h6 class="mb-0 fw-bold">${cust.name}</h6>
                                <small class="text-muted">${cust.email}</small>
                            </div>
                            <span class="text-muted small">${new Date(cust.created_at).toLocaleDateString()}</span>
                        </div>
                    `;
                });
            } else {
                custList.innerHTML = '<p class="text-muted small">No customer signups yet.</p>';
            }
        }
    } catch (err) {
        console.error(err);
    }
}

// Render line chart monthly revenue
function renderRevenueChart(monthlyData) {
    const ctx = document.getElementById("monthlyRevChart").getContext("2d");
    if (revenueChartInstance) revenueChartInstance.destroy();

    const labels = monthlyData.map(d => d.month);
    const revenues = monthlyData.map(d => d.revenue);

    const chartTextColor = getComputedStyle(document.body).getPropertyValue("--text-secondary").trim();
    const chartGridColor = getComputedStyle(document.body).getPropertyValue("--border").trim();
    revenueChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [{
                label: 'Monthly Revenue (₹)',
                data: revenues,
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { grid: { color: chartGridColor }, ticks: { color: chartTextColor } },
                x: { grid: { display: false }, ticks: { color: chartTextColor } }
            }
        }
    });
}

// Render doughnut service chart distribution
function renderServiceChart(serviceData) {
    const ctx = document.getElementById("serviceDistChart").getContext("2d");
    if (serviceChartInstance) serviceChartInstance.destroy();

    const labels = serviceData.map(d => d.service_type.replace('_', ' ').toUpperCase());
    const counts = serviceData.map(d => d.count);

    const chartTextColor = getComputedStyle(document.body).getPropertyValue("--text-secondary").trim();
    serviceChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: counts,
                backgroundColor: ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#a5b4fc', '#059669'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom', labels: { color: chartTextColor, boxWidth: 12 } }
            }
        }
    });
}

// Load customer booking orders
async function loadAllBookingsList() {
    const tbody = document.querySelector("#adminBookingsTable tbody");
    if (!tbody) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/bookings`);
        const data = await res.json();

        tbody.innerHTML = "";
        
        if (data.success && data.bookings && data.bookings.length > 0) {
            data.bookings.forEach(booking => {
                const amount = booking.amount ? `₹${(booking.amount/100).toFixed(2)}` : "Free";
                const row = `
                    <tr>
                        <td>#${booking.id}</td>
                        <td class="fw-bold">${booking.customer_name}</td>
                        <td>${booking.customer_email}</td>
                        <td class="text-capitalize">${booking.service_type.replace('_', ' ')}</td>
                        <td>${booking.vehicle_type}</td>
                        <td class="small text-truncate" style="max-width: 150px;" title="${booking.location}">${booking.location}</td>
                        <td class="small">${booking.issue_text || "-"}</td>
                        <td>
                            <select id="status-${booking.id}" class="form-select form-control-custom py-1 px-2" style="width: auto;">
                                <option value="pending" ${booking.status === "pending" ? "selected" : ""}>Pending</option>
                                <option value="assigned" ${booking.status === "assigned" ? "selected" : ""}>Assigned</option>
                                <option value="accepted" ${booking.status === "accepted" ? "selected" : ""}>Accepted</option>
                                <option value="on_the_way" ${booking.status === "on_the_way" ? "selected" : ""}>On The Way</option>
                                <option value="arrived" ${booking.status === "arrived" ? "selected" : ""}>Arrived</option>
                                <option value="started" ${booking.status === "started" ? "selected" : ""}>Started</option>
                                <option value="completed" ${booking.status === "completed" ? "selected" : ""}>Completed</option>
                                <option value="cancelled" ${booking.status === "cancelled" ? "selected" : ""}>Cancelled</option>
                            </select>
                        </td>
                        <td>
                            <span class="badge ${booking.payment_status === "paid" ? "bg-success" : "bg-warning"}">${booking.payment_status}</span>
                        </td>
                        <td>
                            <input type="email" id="mech-${booking.id}" class="form-control form-control-custom py-1 px-2" value="${booking.assigned_mechanic_email || ""}" placeholder="mechanic email" style="font-size:13px; min-width: 140px;">
                        </td>
                        <td>
                            <button class="btn btn-sm btn-indigo" onclick="saveAdminBookingAssignment(${booking.id})"><i class="fa-solid fa-save"></i> Save</button>
                        </td>
                    </tr>
                `;
                tbody.innerHTML += row;
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="11" class="text-center text-muted">No bookings found.</td></tr>';
        }
    } catch (err) {
        console.error(err);
    }
}

// Update Booking assignment from list
async function saveAdminBookingAssignment(bookingId) {
    const status = document.getElementById(`status-${bookingId}`).value;
    const mech = document.getElementById(`mech-${bookingId}`).value.trim();

    try {
        const res = await fetch(`${API_BASE}/api/admin/bookings/${bookingId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status, assigned_mechanic_email: mech })
        });
        const data = await res.json();
        
        if (data.success) {
            showToast("Booking reassignment saved successfully!", "success");
            loadAllBookingsList();
            loadAdminDashboardStats();
        } else {
            showToast(data.message || "Failed to update booking", "danger");
        }
    } catch (err) {
        console.error(err);
        showToast("Connection to update booking failed", "danger");
    }
}

// Load Registered mechanics
async function loadMechanicsList() {
    const tbody = document.getElementById("adminMechanicList");
    if (!tbody) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/mechanics`);
        const data = await res.json();

        tbody.innerHTML = "";
        if (data.success && data.mechanics && data.mechanics.length > 0) {
            data.mechanics.forEach(mech => {
                const lat = mech.latitude ? mech.latitude.toFixed(4) : "-";
                const lng = mech.longitude ? mech.longitude.toFixed(4) : "-";
                const row = `
                    <tr>
                        <td>#${mech.id}</td>
                        <td class="fw-bold">${mech.name}</td>
                        <td>${mech.email}</td>
                        <td>${mech.phone || "N/A"}</td>
                        <td class="small">${lat}, ${lng}</td>
                        <td><span class="badge ${mech.status === "available" ? "bg-success" : mech.status === "busy" ? "bg-warning" : "bg-secondary"}">${mech.status}</span></td>
                        <td>
                            <button class="btn btn-sm btn-outline-info me-1" onclick="editMechanicProfile(${mech.id}, '${mech.name}', '${mech.email}', '${mech.phone}', '${mech.status}')"><i class="fa-solid fa-edit"></i></button>
                            <button class="btn btn-sm btn-outline-danger" onclick="deleteMechanicProfile(${mech.id})"><i class="fa-solid fa-trash"></i></button>
                        </td>
                    </tr>
                `;
                tbody.innerHTML += row;
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted">No mechanics profiles found.</td></tr>';
        }
    } catch (err) {
        console.error(err);
    }
}

// Set form to edit state
function editMechanicProfile(id, name, email, phone, status) {
    document.getElementById("editMechId").value = id;
    document.getElementById("mechName").value = name;
    document.getElementById("mechEmail").value = email;
    document.getElementById("mechPhone").value = phone;
    document.getElementById("mechStatus").value = status;

    // Toggle password fields for updates
    document.getElementById("mechEmailWrapper").classList.add("d-none");
    document.getElementById("mechPassWrapper").classList.add("d-none");
    document.getElementById("cancelMechEditBtn").classList.remove("d-none");
    
    document.getElementById("mechFormTitle").innerHTML = '<i class="fa-solid fa-user-pen text-indigo me-2"></i>Edit Mechanic Profile';
    document.getElementById("mechSubmitBtn").innerText = "Save Changes";
}

// Reset form
function resetMechanicForm() {
    document.getElementById("editMechId").value = "";
    document.getElementById("addMechanicForm").reset();

    document.getElementById("mechEmailWrapper").classList.remove("d-none");
    document.getElementById("mechPassWrapper").classList.remove("d-none");
    document.getElementById("cancelMechEditBtn").classList.add("d-none");
    
    document.getElementById("mechFormTitle").innerHTML = '<i class="fa-solid fa-user-plus text-indigo me-2"></i>Add Mechanic Profile';
    document.getElementById("mechSubmitBtn").innerText = "Register Profile";
}

// Delete mechanic
async function deleteMechanicProfile(id) {
    if (!confirm("Are you sure you want to delete this mechanic profile?")) return;
    try {
        const res = await fetch(`${API_BASE}/api/admin/mechanics/${id}`, { method: "DELETE" });
        const data = await res.json();
        if (data.success) {
            showToast("Mechanic profile deleted successfully", "success");
            loadMechanicsList();
            loadAdminDashboardStats();
        }
    } catch (err) {
        showToast("Connection to deletion endpoint failed", "danger");
    }
}

// Load registered Customers
async function loadCustomersList() {
    const tbody = document.getElementById("adminCustomerList");
    if (!tbody) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/customers`);
        const data = await res.json();

        tbody.innerHTML = "";
        if (data.success && data.customers && data.customers.length > 0) {
            data.customers.forEach(cust => {
                tbody.innerHTML += `
                    <tr>
                        <td>#${cust.id}</td>
                        <td class="fw-bold">${cust.name}</td>
                        <td>${cust.email}</td>
                        <td>${new Date(cust.created_at).toLocaleString()}</td>
                    </tr>
                `;
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted">No customers registered yet.</td></tr>';
        }
    } catch (err) {
        console.error(err);
    }
}

// Load Pricing Rate Cards packages
async function loadPackagesRateCards() {
    const tbody = document.getElementById("adminPackageList");
    if (!tbody) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/packages`);
        const data = await res.json();

        tbody.innerHTML = "";
        if (data.success && data.packages && data.packages.length > 0) {
            data.packages.forEach(pkg => {
                tbody.innerHTML += `
                    <tr>
                        <td>#${pkg.id}</td>
                        <td class="fw-bold">${pkg.name}</td>
                        <td class="text-capitalize text-indigo">${pkg.service_type.replace('_', ' ')}</td>
                        <td class="fw-bold text-success">₹${pkg.price.toFixed(2)}</td>
                        <td class="small text-muted">${pkg.description}</td>
                        <td>
                            <button class="btn btn-sm btn-outline-indigo" onclick="openPricingEditModal(${pkg.id}, ${pkg.price}, '${pkg.description.replace(/'/g, "\\'")}')"><i class="fa-solid fa-tags"></i> Edit Rate</button>
                        </td>
                    </tr>
                `;
            });
        }
    } catch (err) {
        console.error(err);
    }
}

function openPricingEditModal(id, price, desc) {
    document.getElementById("editPkgId").value = id;
    document.getElementById("editPkgPrice").value = price;
    document.getElementById("editPkgDesc").value = desc;

    const modal = new bootstrap.Modal(document.getElementById("editPackageModal"));
    modal.show();
}

// Load Payments Ledger
async function loadPaymentsLedger() {
    const tbody = document.getElementById("adminPaymentsList");
    if (!tbody) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/payments`, { credentials: "include" });
        const data = await res.json();

        tbody.innerHTML = "";
        if (data.success && data.payments && data.payments.length > 0) {
            data.payments.forEach(pay => {
                const dateStr = pay.created_at ? new Date(pay.created_at).toLocaleString('en-IN') : "N/A";
                const quoteRef = pay.quote_id ? `<span class="badge bg-indigo">#${pay.quote_id}</span>` : '<span class="text-muted small">Standard</span>';
                const statusBadge = pay.status === "paid" 
                    ? '<span class="badge bg-success">PAID</span>' 
                    : (pay.status === "pending" ? '<span class="badge bg-warning">PENDING</span>' : '<span class="badge bg-danger">FAILED</span>');

                tbody.innerHTML += `
                    <tr>
                        <td>#${pay.id}</td>
                        <td><strong>#${pay.booking_id}</strong></td>
                        <td>${quoteRef}</td>
                        <td>
                            <strong class="text-light d-block">${pay.customer_name || "Customer"}</strong>
                            <small class="text-muted">${pay.customer_email || pay.booking_customer_email || "N/A"}</small>
                        </td>
                        <td><span class="badge bg-secondary text-capitalize">${(pay.service_type || "").replace('_', ' ')}</span></td>
                        <td class="fw-bold text-success">${formatIndianCurrency(pay.amount)}</td>
                        <td><small class="font-monospace text-muted">${pay.razorpay_payment_id || pay.razorpay_order_id || "N/A"}</small></td>
                        <td>${statusBadge}</td>
                        <td class="small text-muted">${dateStr}</td>
                    </tr>
                `;
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="9" class="text-center text-muted py-4">No payment transactions recorded yet.</td></tr>';
        }
    } catch (err) {
        console.error("Failed to load payments ledger:", err);
        tbody.innerHTML = '<tr><td colspan="9" class="text-center text-danger py-4">Error loading payments data.</td></tr>';
    }
}

