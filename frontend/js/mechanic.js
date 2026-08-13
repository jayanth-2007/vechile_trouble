// Mechanic Portal Actions
let activeBookingId = null;
let navigationMap = null;
let navigationCustomerMarker = null;
let navigationMechanicMarker = null;
let mechanicCoords = [17.4461, 78.3816]; // Default raviteja starting position
let geoInterval = null;

async function loadMechanicDashboard(email) {
    // Duty Status Selector Listener
    const statusSelect = document.getElementById("mechanicStatusSelect");
    
    // Load Stats
    await fetchMechanicStats(email);
    
    // Load assigned jobs list
    await loadMechanicJobs(email);

    // Initial status select sync from stats
    statusSelect.onchange = async function () {
        const status = this.value;
        try {
            const res = await fetch(`${API_BASE}/api/mechanic/location`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    mechanic_email: email,
                    latitude: mechanicCoords[0],
                    longitude: mechanicCoords[1]
                })
            });
            // We can also trigger a database update for mechanics status by matching email
            // Let's call a fetch endpoint specifically for status change
            await fetch(`${API_BASE}/api/admin/mechanics/status-update`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, status })
            });
            showToast(`Status updated to ${status.toUpperCase()}`, "success");
        } catch (err) {
            console.error(err);
        }
    };

    // Refresh button
    const refreshBtn = document.getElementById("refreshJobsBtn");
    if (refreshBtn) refreshBtn.onclick = () => loadMechanicJobs(email);

    // Complete Job form submit
    const completeForm = document.getElementById("completeJobForm");
    if (completeForm) {
        completeForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const imgUrl = document.getElementById("serviceImgUrl").value;
            
            try {
                const res = await fetch(`${API_BASE}/api/mechanic/bookings/${activeBookingId}`, {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        status: "completed",
                        remarks: `Service completed successfully. Proof: ${imgUrl || "none"}`
                    })
                });
                const data = await res.json();
                if (data.success) {
                    showToast("Job completed successfully!", "success");
                    
                    // Close Modal
                    const modalEl = document.getElementById("uploadPhotoModal");
                    const modal = bootstrap.Modal.getInstance(modalEl);
                    if (modal) modal.hide();

                    // Stop geo reporting
                    if (geoInterval) clearInterval(geoInterval);
                    activeBookingId = null;
                    document.getElementById("activeJobCard").classList.add("d-none");
                    
                    loadMechanicDashboard(email);
                } else {
                    showToast(data.message || "Failed to complete job", "danger");
                }
            } catch (err) {
                console.error(err);
                showToast("Connection to server failed", "danger");
            }
        });
    }
}

// Fetch Mechanic stats (earnings, ratings, reviews)
async function fetchMechanicStats(email) {
    try {
        const res = await fetch(`${API_BASE}/api/mechanic/stats/${encodeURIComponent(email)}`);
        const data = await res.json();
        
        if (data.success && data.stats) {
            const stats = data.stats;
            document.getElementById("mechEarnings").innerText = `₹${stats.earnings.toFixed(2)}`;
            document.getElementById("mechCompletedJobs").innerText = stats.completed_jobs;
            document.getElementById("mechAvgRating").innerText = `${stats.average_rating.toFixed(1)} ★ (${stats.ratings_count} ratings)`;
            
            // Sync status select from DB status if needed, defaults to available
            
            // Populate Reviews
            const list = document.getElementById("mechReviewsList");
            if (list) {
                list.innerHTML = "";
                if (stats.recent_reviews && stats.recent_reviews.length > 0) {
                    stats.recent_reviews.forEach(rev => {
                        const item = `
                            <div class="list-group-item bg-transparent text-light border-secondary p-3 mb-2 rounded glass-panel">
                                <div class="d-flex justify-content-between align-items-center mb-1">
                                    <strong class="text-indigo">${rev.customer_email.split('@')[0]}</strong>
                                    <span class="text-warning">${"★".repeat(rev.rating)}</span>
                                </div>
                                <p class="text-muted small mb-0">"${rev.comment}"</p>
                            </div>
                        `;
                        list.innerHTML += item;
                    });
                } else {
                    list.innerHTML = '<p class="text-muted small py-2">No reviews received yet.</p>';
                }
            }
        }
    } catch (err) {
        console.error(err);
    }
}

// Load Assigned Jobs
async function loadMechanicJobs(email) {
    const tbody = document.querySelector("#mechanicJobsTable tbody");
    if (!tbody) return;

    try {
        const res = await fetch(`${API_BASE}/api/mechanic/bookings/${encodeURIComponent(email)}`);
        const data = await res.json();

        tbody.innerHTML = "";
        let activeJob = null;

        if (data.success && data.bookings && data.bookings.length > 0) {
            data.bookings.forEach(booking => {
                // Check if there is an active job in progress
                if (!["completed", "cancelled"].includes(booking.status)) {
                    activeJob = booking;
                }

                const action = !["completed", "cancelled"].includes(booking.status) 
                    ? `<button class="btn btn-sm btn-indigo" onclick="selectActiveJob(${booking.id})"><i class="fa-solid fa-folder-open"></i> Manage</button>`
                    : `<span class="text-muted small">None</span>`;

                const row = `
                    <tr>
                        <td>#${booking.id}</td>
                        <td class="fw-bold">${booking.customer_name}</td>
                        <td class="text-capitalize">${booking.service_type.replace('_', ' ')}</td>
                        <td>${booking.vehicle_type}</td>
                        <td class="small text-truncate" style="max-width:180px;" title="${booking.location}">${booking.location}</td>
                        <td class="small">${booking.issue_text || "-"}</td>
                        <td><span class="badge ${booking.status === "completed" ? "bg-success" : booking.status === "cancelled" ? "bg-danger" : "bg-warning"} text-uppercase">${booking.status}</span></td>
                        <td>${action}</td>
                    </tr>
                `;
                tbody.innerHTML += row;
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">No assigned jobs found.</td></tr>';
        }

        // Auto load active job if found
        if (activeJob) {
            renderActiveJobCard(activeJob);
        } else {
            document.getElementById("activeJobCard").classList.add("d-none");
        }

    } catch (err) {
        console.error(err);
    }
}

// Select active job from history click
async function selectActiveJob(bookingId) {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    try {
        const res = await fetch(`${API_BASE}/api/mechanic/bookings/${encodeURIComponent(user.email)}`);
        const data = await res.json();
        if (data.success && data.bookings) {
            const job = data.bookings.find(b => b.id === bookingId);
            if (job) renderActiveJobCard(job);
        }
    } catch (err) {
        console.error(err);
    }
}

// Render active job card with navigation details
function renderActiveJobCard(job) {
    activeBookingId = job.id;
    const card = document.getElementById("activeJobCard");
    card.classList.remove("d-none");
    
    // Scroll to job details card
    card.scrollIntoView({ behavior: 'smooth' });

    // Set texts
    document.getElementById("jobStatusBadge").innerText = job.status;
    document.getElementById("jobLocationText").innerText = job.location;
    document.getElementById("jobCustomerName").innerText = job.customer_name;
    document.getElementById("jobServiceType").innerText = job.service_type.replace('_', ' ');
    document.getElementById("jobVehicleType").innerText = job.vehicle_type;
    document.getElementById("jobIssueText").innerText = job.issue_text || "No details provided";
    
    // Call link
    document.getElementById("callCustomerBtn").href = `tel:9876543210`; // simulated fallback phone

    // Buttons visibility setup based on active status workflow
    const acceptBtn = document.getElementById("jobAcceptBtn");
    const wayBtn = document.getElementById("jobWayBtn");
    const arriveBtn = document.getElementById("jobArriveBtn");
    const startBtn = document.getElementById("jobStartBtn");
    const completeBtn = document.getElementById("jobCompleteBtn");
    const rejectBtn = document.getElementById("jobRejectBtn");

    // Hide all first
    [acceptBtn, wayBtn, arriveBtn, startBtn, completeBtn, rejectBtn].forEach(b => b.classList.add("d-none"));

    if (job.status === "assigned") {
        acceptBtn.classList.remove("d-none");
        rejectBtn.classList.remove("d-none");
    } else if (job.status === "accepted") {
        wayBtn.classList.remove("d-none");
    } else if (job.status === "on_the_way") {
        arriveBtn.classList.remove("d-none");
    } else if (job.status === "arrived") {
        startBtn.classList.remove("d-none");
    } else if (job.status === "started") {
        completeBtn.classList.remove("d-none");
    }

    // Map Integration
    const custLat = parseFloat(job.latitude);
    const custLng = parseFloat(job.longitude);

    if (custLat && custLng) {
        if (!navigationMap) {
            navigationMap = L.map("map").setView([custLat, custLng], 13);
            L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
                attribution: "© OpenStreetMap contributors"
            }).addTo(navigationMap);
        }

        // Draw Pins
        if (navigationCustomerMarker) navigationMap.removeLayer(navigationCustomerMarker);
        navigationCustomerMarker = L.marker([custLat, custLng]).addTo(navigationMap)
            .bindPopup(`Customer: ${job.customer_name}`).openPopup();

        if (navigationMechanicMarker) navigationMap.removeLayer(navigationMechanicMarker);
        
        const mechIcon = L.icon({
            iconUrl: 'https://cdn-icons-png.flaticon.com/512/1048/1048313.png',
            iconSize: [35, 35],
            iconAnchor: [17, 35]
        });

        navigationMechanicMarker = L.marker([mechanicCoords[0], mechanicCoords[1]], { icon: mechIcon }).addTo(navigationMap)
            .bindPopup("Your Location");

        // Fit Bounds
        const bounds = new L.featureGroup([navigationCustomerMarker, navigationMechanicMarker]);
        navigationMap.fitBounds(bounds.getBounds().pad(0.2));

        // Start dynamic location update reporting simulation
        startGeoLocationSimulation(job.id, custLat, custLng);
    }

    // Set button click handlers
    acceptBtn.onclick = () => updateJobStatus(job.id, "accepted", "Mechanic accepted job");
    wayBtn.onclick = () => updateJobStatus(job.id, "on_the_way", "Mechanic is on the way to your location");
    arriveBtn.onclick = () => updateJobStatus(job.id, "arrived", "Mechanic has arrived at location");
    startBtn.onclick = () => updateJobStatus(job.id, "started", "Service started");
    rejectBtn.onclick = () => rejectJobAssignment(job.id);
}

// Reject job
async function rejectJobAssignment(bookingId) {
    if (!confirm("Are you sure you want to reject this job?")) return;
    await updateJobStatus(bookingId, "pending", "Mechanic rejected job. Seeking another agent.");
    activeBookingId = null;
    document.getElementById("activeJobCard").classList.add("d-none");
    if (geoInterval) clearInterval(geoInterval);
}

// Update status handler
async function updateJobStatus(bookingId, status, remarks) {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    try {
        const res = await fetch(`${API_BASE}/api/mechanic/bookings/${bookingId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status, remarks })
        });
        const data = await res.json();
        if (data.success) {
            showToast(`Job status updated to ${status.toUpperCase()}`, "success");
            loadMechanicDashboard(user.email);
        } else {
            showToast(data.message || "Failed to update status", "danger");
        }
    } catch (err) {
        console.error(err);
        showToast("Server error during update", "danger");
    }
}

// Simulate mechanic movement towards customer coordinates dynamically
function startGeoLocationSimulation(bookingId, destLat, destLng) {
    if (geoInterval) clearInterval(geoInterval);

    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));

    // Reset starting point coords slightly away from customer to demonstrate live movement tracking
    mechanicCoords = [destLat + 0.015, destLng - 0.015]; 

    geoInterval = setInterval(async () => {
        // Move 10% closer to customer
        const dLat = destLat - mechanicCoords[0];
        const dLng = destLng - mechanicCoords[1];

        if (Math.abs(dLat) < 0.0001 && Math.abs(dLng) < 0.0001) {
            clearInterval(geoInterval);
            console.log("Arrived simulation completed");
            return;
        }

        mechanicCoords[0] += dLat * 0.15;
        mechanicCoords[1] += dLng * 0.15;

        // Draw marker
        if (navigationMechanicMarker && navigationMap) {
            navigationMechanicMarker.setLatLng([mechanicCoords[0], mechanicCoords[1]]);
        }

        // Send coordinates report to backend
        try {
            await fetch(`${API_BASE}/api/mechanic/location`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    mechanic_email: user.email,
                    booking_id: bookingId,
                    latitude: mechanicCoords[0],
                    longitude: mechanicCoords[1]
                })
            });
        } catch (err) {
            console.log("Geo report failed", err);
        }
    }, 4500);
}
