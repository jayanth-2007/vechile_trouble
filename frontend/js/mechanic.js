// Mechanic Portal Actions
let activeBookingId = null;
let currentActiveQuote = null;
let navigationMap = null;
let navigationCustomerMarker = null;
let navigationMechanicMarker = null;
let mechanicCoords = [17.4461, 78.3816]; // Default raviteja starting position
let geoInterval = null;

async function loadMechanicDashboard(email) {
    // Setup Quotation Modal handlers
    setupQuoteModalHandlers();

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
        completeForm.onsubmit = async function (e) {
            e.preventDefault();
            const imgUrl = document.getElementById("serviceImgUrl").value;
            const bookingId = Number(completeForm.dataset.bookingId || activeBookingId);
            if (!Number.isInteger(bookingId) || bookingId <= 0) {
                showToast("Select an active job before completing it", "warning");
                return;
            }
            
            try {
                const res = await fetch(`${API_BASE}/api/mechanic/bookings/${bookingId}`, {
                    method: "PUT",
                    credentials: "include",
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
        };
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
        const res = await fetch(`${API_BASE}/api/mechanic/bookings/${encodeURIComponent(email)}`, { credentials: "include" });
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
        const res = await fetch(`${API_BASE}/api/mechanic/bookings/${encodeURIComponent(user.email)}`, { credentials: "include" });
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

    // Load active quotation state for this job
    loadBookingQuotes(job.id);

    // Buttons visibility setup based on active status workflow
    const acceptBtn = document.getElementById("jobAcceptBtn");
    const wayBtn = document.getElementById("jobWayBtn");
    const arriveBtn = document.getElementById("jobArriveBtn");
    const inspectBtn = document.getElementById("jobInspectBtn");
    const createQuoteBtn = document.getElementById("jobCreateQuoteBtn");
    const startBtn = document.getElementById("jobStartBtn");
    const completeBtn = document.getElementById("jobCompleteBtn");
    const rejectBtn = document.getElementById("jobRejectBtn");

    // Hide all first
    [acceptBtn, wayBtn, arriveBtn, inspectBtn, createQuoteBtn, startBtn, completeBtn, rejectBtn].forEach(b => {
        if (b) b.classList.add("d-none");
    });

    if (job.status === "assigned") {
        acceptBtn.classList.remove("d-none");
        rejectBtn.classList.remove("d-none");
    } else if (job.status === "accepted") {
        wayBtn.classList.remove("d-none");
        if (inspectBtn) inspectBtn.classList.remove("d-none");
    } else if (job.status === "on_the_way") {
        arriveBtn.classList.remove("d-none");
    } else if (job.status === "arrived") {
        if (inspectBtn) inspectBtn.classList.remove("d-none");
        startBtn.classList.remove("d-none");
    } else if (job.status === "inspecting") {
        if (createQuoteBtn) createQuoteBtn.classList.remove("d-none");
        startBtn.classList.remove("d-none");
        completeBtn.classList.remove("d-none");
    } else if (job.status === "started") {
        if (createQuoteBtn) createQuoteBtn.classList.remove("d-none");
        completeBtn.classList.remove("d-none");
    }

    // Complete button validation
    completeBtn.dataset.bookingId = String(job.id);
    completeBtn.onclick = () => {
        // Enforce quotation payment rule for repair/breakdown
        if (job.service_type === "mechanic") {
            if (!currentActiveQuote) {
                showToast("Cannot complete job: A quotation must be created, approved, and paid first.", "warning");
                return;
            }
            if (currentActiveQuote.status !== "paid" || job.payment_status !== "paid") {
                showToast(`Cannot complete job: Quotation of ₹${currentActiveQuote.total_amount.toFixed(2)} must be approved and paid by customer first.`, "warning");
                return;
            }
        } else if (currentActiveQuote && currentActiveQuote.status !== "paid") {
            showToast(`Cannot complete job: Quotation of ₹${currentActiveQuote.total_amount.toFixed(2)} is unpaid.`, "warning");
            return;
        }

        const modalEl = document.getElementById("uploadPhotoModal");
        if (!window.bootstrap || !modalEl) {
            showToast("Completion confirmation is unavailable. Please refresh the page.", "danger");
            return;
        }
        document.getElementById("completeJobForm").dataset.bookingId = String(job.id);
        bootstrap.Modal.getOrCreateInstance(modalEl).show();
    };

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
    if (inspectBtn) inspectBtn.onclick = () => updateJobStatus(job.id, "inspecting", "Mechanic started vehicle inspection");
    if (createQuoteBtn) createQuoteBtn.onclick = () => openCreateQuoteModal(job.id);
    startBtn.onclick = () => updateJobStatus(job.id, "started", "Service started");
    rejectBtn.onclick = () => rejectJobAssignment(job.id);
}

// Quotation Modal & Creation Logic
function setupQuoteModalHandlers() {
    const addBtn = document.getElementById("addQuoteItemBtn");
    if (addBtn) {
        addBtn.onclick = () => addQuoteItemRow("", "parts", 1, 0);
    }

    const quoteForm = document.getElementById("quoteForm");
    if (quoteForm && !quoteForm.dataset.initialized) {
        quoteForm.dataset.initialized = "true";
        quoteForm.onsubmit = async function (e) {
            e.preventDefault();
            const bookingId = activeBookingId;
            if (!bookingId) {
                showToast("No active job selected", "warning");
                return;
            }

            const rows = document.querySelectorAll("#quoteItemsBody tr");
            if (rows.length === 0) {
                showToast("Please add at least one line item", "warning");
                return;
            }

            const items = [];
            let hasError = false;

            rows.forEach((row, idx) => {
                const desc = row.querySelector(".item-desc")?.value.trim();
                const cat = row.querySelector(".item-cat")?.value;
                const qty = parseFloat(row.querySelector(".item-qty")?.value);
                const price = parseFloat(row.querySelector(".item-price")?.value);

                if (!desc) {
                    showToast(`Item #${idx + 1} description is required`, "warning");
                    hasError = true;
                    return;
                }
                if (isNaN(qty) || qty <= 0) {
                    showToast(`Item #${idx + 1} quantity must be greater than 0`, "warning");
                    hasError = true;
                    return;
                }
                if (isNaN(price) || price < 0) {
                    showToast(`Item #${idx + 1} unit price cannot be negative`, "warning");
                    hasError = true;
                    return;
                }

                items.push({
                    description: desc,
                    category: cat || "parts",
                    quantity: qty,
                    unit_price: price
                });
            });

            if (hasError) return;

            const mechanicNotes = document.getElementById("quoteMechanicNotes")?.value.trim() || "";

            try {
                const sendBtn = document.getElementById("sendQuoteBtn");
                sendBtn.disabled = true;
                sendBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-2"></i>Submitting Quote...';

                const res = await fetch(`${API_BASE}/api/mechanic/quotes`, {
                    method: "POST",
                    credentials: "include",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        booking_id: bookingId,
                        items: items,
                        mechanic_notes: mechanicNotes
                    })
                });
                const data = await res.json();
                sendBtn.disabled = false;
                sendBtn.innerHTML = '<i class="fa-solid fa-paper-plane me-2"></i>Send Quote to Customer';

                if (data.success) {
                    showToast(`Quotation #${data.quote_id} of ₹${data.total_amount.toFixed(2)} sent to customer!`, "success");
                    const modalEl = document.getElementById("createQuoteModal");
                    const modal = bootstrap.Modal.getInstance(modalEl);
                    if (modal) modal.hide();

                    await loadBookingQuotes(bookingId);
                    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
                    if (user && user.email) loadMechanicDashboard(user.email);
                } else {
                    showToast(data.message || "Failed to create quote", "danger");
                }
            } catch (err) {
                console.error(err);
                showToast("Connection to quote API failed", "danger");
            }
        };
    }
}

function openCreateQuoteModal(bookingId) {
    activeBookingId = bookingId;
    const tbody = document.getElementById("quoteItemsBody");
    if (!tbody) return;
    tbody.innerHTML = "";

    // Default template items as requested in specification
    addQuoteItemRow("Battery replacement", "parts", 1, 2500);
    addQuoteItemRow("Labour charges", "labour", 1, 300);
    addQuoteItemRow("Diagnostic inspection", "inspection", 1, 100);

    updateQuoteModalPreview();

    const modalEl = document.getElementById("createQuoteModal");
    if (modalEl) {
        const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
        modal.show();
    }
}

function addQuoteItemRow(desc = "", category = "parts", qty = 1, unitPrice = 0) {
    const tbody = document.getElementById("quoteItemsBody");
    if (!tbody) return;

    const tr = document.createElement("tr");
    tr.innerHTML = `
        <td>
            <input type="text" class="form-control form-control-custom item-desc" placeholder="e.g. Battery replacement" value="${desc}" required>
        </td>
        <td>
            <select class="form-select form-control-custom item-cat">
                <option value="parts" ${category === "parts" ? "selected" : ""}>Parts</option>
                <option value="labour" ${category === "labour" ? "selected" : ""}>Labour</option>
                <option value="inspection" ${category === "inspection" ? "selected" : ""}>Inspection</option>
                <option value="other" ${category === "other" ? "selected" : ""}>Other</option>
            </select>
        </td>
        <td>
            <input type="number" class="form-control form-control-custom item-qty" min="1" step="1" value="${qty}" required>
        </td>
        <td>
            <input type="number" class="form-control form-control-custom item-price" min="0" step="0.01" value="${unitPrice}" required>
        </td>
        <td class="text-center">
            <button type="button" class="btn btn-sm btn-outline-danger remove-item-btn"><i class="fa-solid fa-trash"></i></button>
        </td>
    `;

    tr.querySelector(".remove-item-btn").onclick = () => {
        tr.remove();
        updateQuoteModalPreview();
    };

    tr.querySelectorAll("input, select").forEach(el => {
        el.addEventListener("input", updateQuoteModalPreview);
        el.addEventListener("change", updateQuoteModalPreview);
    });

    tbody.appendChild(tr);
    updateQuoteModalPreview();
}

function updateQuoteModalPreview() {
    const rows = document.querySelectorAll("#quoteItemsBody tr");
    let parts = 0;
    let labour = 0;
    let inspection = 0;
    let additional = 0;

    rows.forEach(row => {
        const cat = row.querySelector(".item-cat")?.value || "parts";
        const qty = parseFloat(row.querySelector(".item-qty")?.value) || 0;
        const price = parseFloat(row.querySelector(".item-price")?.value) || 0;
        const total = qty * price;

        if (cat === "parts") parts += total;
        else if (cat === "labour") labour += total;
        else if (cat === "inspection") inspection += total;
        else additional += total;
    });

    const grand = parts + labour + inspection + additional;

    const pParts = document.getElementById("previewPartsTotal");
    const pLabour = document.getElementById("previewLabourTotal");
    const pInsp = document.getElementById("previewInspectionTotal");
    const pGrand = document.getElementById("previewGrandTotal");

    if (pParts) pParts.innerText = `₹${parts.toFixed(2)}`;
    if (pLabour) pLabour.innerText = `₹${labour.toFixed(2)}`;
    if (pInsp) pInsp.innerText = `₹${inspection.toFixed(2)}`;
    if (pGrand) pGrand.innerText = `₹${grand.toFixed(2)}`;
}

async function loadBookingQuotes(bookingId) {
    const quotePanel = document.getElementById("activeJobQuotePanel");
    if (!quotePanel) return;

    try {
        const res = await fetch(`${API_BASE}/api/mechanic/quotes/${bookingId}`, { credentials: "include" });
        const data = await res.json();

        if (data.success && data.active_quote) {
            currentActiveQuote = data.active_quote;
            const q = data.active_quote;
            quotePanel.classList.remove("d-none");

            const statusBadge = document.getElementById("quoteStatusBadge");
            statusBadge.innerText = q.status.replace('_', ' ').toUpperCase();

            if (q.status === "paid") {
                statusBadge.className = "badge bg-success text-uppercase";
            } else if (q.status === "approved") {
                statusBadge.className = "badge bg-info text-uppercase";
            } else if (q.status === "rejected") {
                statusBadge.className = "badge bg-danger text-uppercase";
            } else {
                statusBadge.className = "badge bg-warning text-uppercase";
            }

            document.getElementById("quoteTotalDisplay").innerText = `₹${q.total_amount.toFixed(2)}`;

            let itemsHtml = '<ul class="list-group list-group-flush mb-0">';
            if (q.items && q.items.length > 0) {
                q.items.forEach(it => {
                    itemsHtml += `
                        <li class="list-group-item bg-transparent px-0 py-1 d-flex justify-content-between text-muted border-secondary">
                            <span>${it.description} <small class="badge bg-secondary ms-1">${it.category}</small> (x${it.quantity})</span>
                            <span class="text-light">₹${it.total.toFixed(2)}</span>
                        </li>
                    `;
                });
            }
            itemsHtml += '</ul>';
            document.getElementById("quoteSummaryContent").innerHTML = itemsHtml;

            // Revision button
            const revWrapper = document.getElementById("quoteRevisedBtnWrapper");
            if (revWrapper) {
                if (q.status === "rejected" || q.status === "sent") {
                    revWrapper.classList.remove("d-none");
                    document.getElementById("createRevisedQuoteBtn").onclick = () => openCreateQuoteModal(bookingId);
                } else {
                    revWrapper.classList.add("d-none");
                }
            }
        } else {
            currentActiveQuote = null;
            quotePanel.classList.add("d-none");
        }
    } catch (err) {
        console.error("Failed to load booking quotes:", err);
    }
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
            credentials: "include",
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
