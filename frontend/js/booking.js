// Booking, Vehicles, Subscriptions, and Notifications Management
let trackingInterval = null;
let trackMap = null;
let trackCustomerMarker = null;
let trackMechanicMarker = null;
let userBenefits = {
    has_priority_booking: false,
    discount_percent: 0,
    free_inspections: false,
    free_fuel_delivery: false
};

document.addEventListener("DOMContentLoaded", function () {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    if (!user || user.role !== "customer") return;

    const dashboardTabs = {
        "book-tab": { sectionId: "bookContent" },
        "history-tab": { sectionId: "historyContent", onShow: loadMyBookingsHistory },
        "vehicles-tab": { sectionId: "vehiclesContent", onShow: loadVehiclesList },
        "subs-tab": { sectionId: "subsContent", onShow: loadActiveSubscription },
        "alerts-tab": { sectionId: "alertsContent", onShow: loadNotificationsFeed }
    };

    const showDashboardSection = (tabId) => {
        const selectedTab = dashboardTabs[tabId];
        if (!selectedTab) return;

        Object.entries(dashboardTabs).forEach(([currentTabId, { sectionId }]) => {
            const tab = document.getElementById(currentTabId);
            const section = document.getElementById(sectionId);
            const isSelected = currentTabId === tabId;

            if (tab) {
                tab.classList.toggle("active", isSelected);
                tab.setAttribute("aria-selected", String(isSelected));
            }

            if (section) {
                section.classList.toggle("show", isSelected);
                section.classList.toggle("active", isSelected);
            }
        });

        if (selectedTab.onShow) selectedTab.onShow();
    };

    Object.keys(dashboardTabs).forEach((tabId) => {
        const tab = document.getElementById(tabId);
        if (!tab) return;

        tab.addEventListener("click", () => showDashboardSection(tabId));
    });

    // Load static setups
    loadVehiclesList();
    loadActiveSubscription();
    loadMyBookingsHistory();
    loadNotificationsFeed();

    // Set polling for notifications
    setInterval(loadNotificationsFeed, 15000);

    // Form element switches
    const serviceCards = document.querySelectorAll(".service-card-btn");
    const serviceTypeInput = document.getElementById("serviceType");
    const fuelSection = document.getElementById("fuelSection");
    const carWashSection = document.getElementById("carWashSection");
    const fuelTypeEl = document.getElementById("fuelType");
    const litresEl = document.getElementById("litres");
    const subscriptionTypeEl = document.getElementById("subscriptionType");

    serviceCards.forEach(card => {
        card.addEventListener("click", function () {
            serviceCards.forEach(c => c.classList.remove("selected"));
            this.classList.add("selected");
            const service = this.dataset.service;
            serviceTypeInput.value = service;

            // Toggle sections
            fuelSection.style.display = service === "refuel" ? "block" : "none";
            carWashSection.style.display = service === "car_wash" ? "block" : "none";

            updatePricePreview();
        });
    });

    if (fuelTypeEl) fuelTypeEl.addEventListener("change", updatePricePreview);
    if (litresEl) litresEl.addEventListener("input", updatePricePreview);
    if (subscriptionTypeEl) subscriptionTypeEl.addEventListener("change", updatePricePreview);

    // Vehicles Profile Form Submit
    const addVehicleForm = document.getElementById("addVehicleForm");
    if (addVehicleForm) {
        addVehicleForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const make = document.getElementById("vehMake").value.trim();
            const model = document.getElementById("vehModel").value.trim();
            const year = document.getElementById("vehYear").value;
            const plate = document.getElementById("vehPlate").value.trim();
            const type = document.getElementById("vehType").value;

            try {
                const res = await fetch(`${API_BASE}/api/vehicles`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        customer_email: user.email,
                        make, model, year, license_plate: plate, type
                    })
                });
                const data = await res.json();
                if (data.success) {
                    showToast("Vehicle registered successfully!", "success");
                    addVehicleForm.reset();
                    loadVehiclesList();
                } else {
                    showToast(data.message || "Failed to add vehicle", "danger");
                }
            } catch (err) {
                console.error(err);
                showToast("Connection to vehicle API failed", "danger");
            }
        });
    }

    // Booking Request Form Submit
    const bookingForm = document.getElementById("bookingForm");
    if (bookingForm) {
        bookingForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const serviceType = serviceTypeInput.value;
            const vehicleType = document.getElementById("vehicleType").value;
            const location = document.getElementById("location").value.trim();
            const latitude = document.getElementById("latitude").value;
            const longitude = document.getElementById("longitude").value;
            const issueText = document.getElementById("issueText").value.trim();
            const fuelType = fuelTypeEl ? fuelTypeEl.value : "";
            const litresValue = litresEl?.value?.trim() || "";
            let litres = null;

            // Litres only applies to refuelling. Never send an empty string (or NaN)
            // to the DECIMAL column for any other service.
            if (serviceType === "refuel") {
                const parsedLitres = Number(litresValue);
                if (!litresValue || !Number.isFinite(parsedLitres) || parsedLitres <= 0) {
                    showToast("Please enter a valid amount of litres greater than 0", "warning");
                    return;
                }
                litres = parsedLitres;
            }
            const subType = subscriptionTypeEl.value;

            if (!vehicleType || !location || !latitude || !longitude) {
                showToast("Please fill all booking coordinates and details", "warning");
                return;
            }

            try {
                const response = await fetch(`${API_BASE}/api/bookings`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        customer_name: user.name,
                        customer_email: user.email,
                        service_type: serviceType,
                        vehicle_type: vehicleType,
                        location,
                        latitude,
                        longitude,
                        issue_text: issueText,
                        fuel_type: fuelType,
                        litres,
                        subscription_type: subType
                    })
                });
                const data = await response.json();

                if (data.success) {
                    showToast(data.message || "Booking created successfully", "success");
                    const assignmentMessage = data.mechanic
                        ? `Mechanic assigned: ${data.mechanic.name} (${data.mechanic.email}), ${data.mechanic.distance_km} km away.`
                        : "Searching for a nearby mechanic. Your request is pending.";
                    
                    if (data.payment_status === "pending") {
                        // Launch payment prompt
                        const paySec = document.getElementById("paymentSection");
                        const bookingMsg = document.getElementById("bookingMsg");
                        const payBtn = document.getElementById("payNowBtn");
                        
                        paySec.classList.remove("d-none");
                        bookingMsg.innerText = `Booking #${data.booking_id} requires payment of ₹${(data.amount/100).toFixed(2)}.`;
                        
                        bookingMsg.innerText += ` ${assignmentMessage}`;

                        // Scroll to payment section
                        paySec.scrollIntoView({ behavior: 'smooth' });

                        // Set key attributes on button
                        payBtn.onclick = () => {
                            startRazorpayCheckout(data.booking_id);
                        };
                    } else {
                        // Free or subscription booking
                        showToast(assignmentMessage, data.mechanic ? "success" : "warning");
                        bookingForm.reset();
                        document.getElementById("location").value = "";
                        document.getElementById("latitude").value = "";
                        document.getElementById("longitude").value = "";
                        if (typeof setLocation === "function" && marker) {
                            map.removeLayer(marker);
                        }
                        loadMyBookingsHistory();
                        // Switch to history tab
                        document.getElementById("history-tab").click();
                    }
                } else {
                    showToast(data.message || "Failed to submit booking", "danger");
                    if (response.status === 403) {
                        const subsTab = document.getElementById("subs-tab");
                        if (subsTab) subsTab.click();
                    }
                }
            } catch (err) {
                console.error(err);
                showToast("Connection to booking server failed", "danger");
            }
        });
    }

    // Refresh Bookings history button
    const refreshBtn = document.getElementById("refreshBookingsBtn");
    if (refreshBtn) {
        refreshBtn.addEventListener("click", loadMyBookingsHistory);
    }

    // Notifications read button
    const markReadBtn = document.getElementById("markReadBtn");
    if (markReadBtn) {
        markReadBtn.addEventListener("click", async function () {
            try {
                const res = await fetch(`${API_BASE}/api/notifications/read`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ user_email: user.email })
                });
                const data = await res.json();
                if (data.success) {
                    showToast("Notifications marked as read", "success");
                    loadNotificationsFeed();
                }
            } catch (err) {
                console.log(err);
            }
        });
    }

    // Modal Rating reviews submission
    const reviewForm = document.getElementById("reviewForm");
    if (reviewForm) {
        reviewForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const bookingId = document.getElementById("revBookingId").value;
            const rating = document.getElementById("revStars").value;
            const comment = document.getElementById("revComment").value.trim();

            try {
                const res = await fetch(`${API_BASE}/api/reviews`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        booking_id: bookingId,
                        customer_email: user.email,
                        rating,
                        comment
                    })
                });
                const data = await res.json();
                if (data.success) {
                    showToast("Thank you for your rating & feedback!", "success");
                    reviewForm.reset();
                    // Close Modal
                    const modalEl = document.getElementById("reviewModal");
                    const modal = bootstrap.Modal.getInstance(modalEl);
                    if (modal) modal.hide();
                    loadMyBookingsHistory();
                } else {
                    showToast(data.message || "Failed to submit review", "danger");
                }
            } catch (err) {
                console.error(err);
                showToast("Connection to reviews server failed", "danger");
            }
        });
    }

    // Setup interactive rating stars
    document.querySelectorAll(".star-btn").forEach(star => {
        star.addEventListener("click", function () {
            const val = this.dataset.star;
            document.getElementById("revStars").value = val;
            
            // Highlight stars
            document.querySelectorAll(".star-btn").forEach(s => {
                const sVal = s.dataset.star;
                if (sVal <= val) {
                    s.className = "fa-solid fa-star star-btn";
                } else {
                    s.className = "fa-regular fa-star star-btn";
                }
            });
        });
    });
});

// Dynamic Price Preview Logic
function updatePricePreview() {
    const service = document.getElementById("serviceType").value;
    const vehicleType = document.getElementById("vehicleType").value;
    const previewEl = document.getElementById("pricePreview");
    
    let base = 299; // Mechanic Diagnoses
    let label = "Estimated Price: ";

    if (service === "mechanic") {
        base = 299;
        // Apply priority fee if requested
        label += `₹${base} (Diagnostic inspection base)`;
    } else if (service === "refuel") {
        const fuel = document.getElementById("fuelType").value;
        const litres = Number(document.getElementById("litres").value || 0);
        if (!fuel || litres <= 0) {
            label = "Please select fuel type and input litres";
        } else {
            const rate = fuel === "petrol" ? 105 : 95;
            let deliveryFee = userBenefits.free_fuel_delivery ? 0 : 50;
            let total = (litres * rate) + deliveryFee;
            
            // apply active sub discount
            if (userBenefits.discount_percent > 0) {
                total = total * (1 - userBenefits.discount_percent/100);
            }
            label += `₹${total.toFixed(2)} (${litres}L × ₹${rate} + ₹${deliveryFee} delivery)`;
        }
    } else if (service === "car_wash") {
        const subType = document.getElementById("subscriptionType").value;
        let price = 199;
        if (subType === "weekly") price = 699;
        else if (subType === "monthly") price = 1299;
        
        label += `₹${price} (${subType.replace('_', ' ').toUpperCase()})`;
    } else if (service === "battery") {
        base = 399;
        label += `₹${base} (Booster check and Jump Start)`;
    } else if (service === "tire_repair") {
        base = 149;
        label += `₹${base} (Roadside Puncture Repair)`;
    } else if (service === "towing") {
        base = 999;
        label += `₹${base} (Flatbed Towing Support)`;
    }

    if (previewEl) previewEl.innerText = label;
}

// Load Registered Vehicles list
async function loadVehiclesList() {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    const select = document.getElementById("vehicleSelect");
    const container = document.getElementById("vehiclesList");
    if (!select || !container) return;

    try {
        const res = await fetch(`${API_BASE}/api/vehicles/${encodeURIComponent(user.email)}`);
        const data = await res.json();
        
        select.innerHTML = '<option value="">-- Select Registered Vehicle --</option>';
        container.innerHTML = "";

        if (data.success && data.vehicles && data.vehicles.length > 0) {
            data.vehicles.forEach(veh => {
                // Populate dropdown option
                const opt = document.createElement("option");
                opt.value = `${veh.make} ${veh.model}`;
                opt.innerText = `${veh.make} ${veh.model} (${veh.license_plate})`;
                select.appendChild(opt);

                // Populate grid view
                const card = `
                    <div class="col-md-6">
                        <div class="glass-panel p-3 d-flex justify-content-between align-items-center">
                            <div>
                                <h5 class="fw-bold mb-1"><i class="fa-solid ${veh.type === "Bike" ? "fa-motorcycle" : "fa-car"} text-indigo me-2"></i>${veh.make} ${veh.model}</h5>
                                <p class="text-muted small mb-0">Plate: <strong>${veh.license_plate}</strong> | Year: ${veh.year}</p>
                            </div>
                            <button class="btn btn-sm btn-outline-danger" onclick="deleteVehicleProfile(${veh.id})"><i class="fa-solid fa-trash"></i></button>
                        </div>
                    </div>
                `;
                container.innerHTML += card;
            });
        } else {
            container.innerHTML = '<div class="col-12"><p class="text-muted">No vehicles registered yet. Please add a vehicle on the right card.</p></div>';
        }
    } catch (err) {
        console.error(err);
    }
}

// Delete Vehicle profile
async function deleteVehicleProfile(id) {
    if (!confirm("Are you sure you want to delete this vehicle profile?")) return;
    try {
        const res = await fetch(`${API_BASE}/api/vehicles/${id}`, { method: "DELETE" });
        const data = await res.json();
        if (data.success) {
            showToast("Vehicle profile deleted successfully", "success");
            loadVehiclesList();
        }
    } catch (err) {
        showToast("Connection to vehicle API failed", "danger");
    }
}

// Load Subscription plans status
async function loadActiveSubscription() {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    const label = document.getElementById("subStatus");
    if (!label) return;

    try {
        const res = await fetch(`${API_BASE}/api/subscriptions/${encodeURIComponent(user.email)}`);
        const data = await res.json();
        
        if (data.success && data.subscriptions && data.subscriptions.length > 0) {
            const active = data.subscriptions[0];
            label.innerText = `${active.plan_name} (${active.remaining_washes} washes left)`;
            label.className = "fw-bold text-success";
            
            // Cache active benefits
            userBenefits = data.benefits;
        } else {
            label.innerText = "No Active Plan";
            label.className = "fw-bold text-muted";
            userBenefits = {
                has_priority_booking: false,
                discount_percent: 0,
                free_inspections: false,
                free_fuel_delivery: false
            };
        }
    } catch (err) {
        console.error(err);
    }
}

// Purchase subscription
async function buySub(plan, period, price) {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    if (!confirm(`Do you want to enroll in the ${plan} Plan for ₹${price}?`)) return;

    try {
        const res = await fetch(`${API_BASE}/api/subscriptions/purchase`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                customer_email: user.email,
                plan_name: plan,
                billing_period: period,
                price
            })
        });
        const data = await res.json();
        if (data.success) {
            if (data.payment_status === "pending") {
                startRazorpayCheckout(data.booking_id);
            } else {
                showToast(`Subscribed to ${plan} Plan successfully!`, "success");
                loadActiveSubscription();
                loadNotificationsFeed();
            }
        } else {
            showToast(data.message || "Failed to purchase plan", "danger");
        }
    } catch (err) {
        showToast("Connection failed", "danger");
    }
}

// Fetch user notifications feed
async function loadNotificationsFeed() {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    const list = document.getElementById("notificationsFeed");
    const badge = document.getElementById("alertBadge");
    if (!list) return;

    try {
        const res = await fetch(`${API_BASE}/api/notifications/${encodeURIComponent(user.email)}`);
        const data = await res.json();

        list.innerHTML = "";
        let unread = 0;

        if (data.success && data.notifications && data.notifications.length > 0) {
            data.notifications.forEach(note => {
                if (note.read_status === 0) unread++;
                
                const time = new Date(note.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
                const item = `
                    <div class="list-group-item bg-transparent text-light border-secondary p-3 my-1 rounded glass-panel ${note.read_status === 0 ? "border-start border-3 border-indigo" : ""}">
                        <div class="d-flex w-100 justify-content-between">
                            <h6 class="mb-1 fw-bold text-indigo"><i class="fa-solid fa-info-circle me-2"></i>${note.title}</h6>
                            <small class="text-muted">${time}</small>
                        </div>
                        <p class="mb-1 text-muted small">${note.message}</p>
                    </div>
                `;
                list.innerHTML += item;
            });
        } else {
            list.innerHTML = '<p class="text-muted text-center py-4">No new notification alerts.</p>';
        }

        if (badge) {
            if (unread > 0) {
                badge.innerText = unread;
                badge.classList.remove("d-none");
            } else {
                badge.classList.add("d-none");
            }
        }
    } catch (err) {
        console.error(err);
    }
}

// Fetch user bookings history
async function loadMyBookingsHistory() {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    const tbody = document.querySelector("#historyTable tbody");
    if (!tbody) return;

    try {
        const response = await fetch(`${API_BASE}/api/bookings/${encodeURIComponent(user.email)}`);
        const data = await response.json();
        
        tbody.innerHTML = "";
        let activeCount = 0;
        let completedCount = 0;

        if (data.success && data.bookings && data.bookings.length > 0) {
            data.bookings.forEach(booking => {
                // Count states
                if (["completed", "cancelled"].includes(booking.status)) {
                    if (booking.status === "completed") completedCount++;
                } else {
                    activeCount++;
                }

                // Setup action buttons dynamically
                let actionBtn = "";
                if (["pending", "assigned", "accepted"].includes(booking.status)) {
                    actionBtn = `<button class="btn btn-sm btn-outline-danger me-1" onclick="cancelBookingOrder(${booking.id})"><i class="fa-solid fa-ban"></i> Cancel</button>`;
                }
                
                if (booking.status === "completed") {
                    actionBtn = `
                        <button class="btn btn-sm btn-outline-warning me-1" onclick="openReviewRatingModal(${booking.id})"><i class="fa-solid fa-star"></i> Rate</button>
                        <button class="btn btn-sm btn-outline-success me-1" onclick="printInvoicePDF(${booking.id})"><i class="fa-solid fa-file-invoice"></i> Invoice</button>
                    `;
                }

                if (!["completed", "cancelled"].includes(booking.status)) {
                    actionBtn += `<button class="btn btn-sm btn-indigo me-1" onclick="startActiveJobTracking(${booking.id})"><i class="fa-solid fa-route"></i> Track</button>`;
                }

                if (booking.service_type === "mechanic") {
                    actionBtn += `<button class="btn btn-sm btn-outline-warning" onclick="checkAndOpenQuoteModal(${booking.id})"><i class="fa-solid fa-file-invoice-dollar"></i> Quote</button>`;
                }

                const price = booking.amount ? `₹${(booking.amount/100).toFixed(2)}` : "Pending Quote";
                const row = `
                    <tr>
                        <td>#${booking.id}</td>
                        <td class="text-capitalize fw-bold">${booking.service_type.replace('_', ' ')}</td>
                        <td>${booking.vehicle_type}</td>
                        <td class="small text-truncate" style="max-width: 150px;" title="${booking.location}">${booking.location}</td>
                        <td>
                            <span class="badge ${booking.status === "completed" ? "bg-success" : booking.status === "cancelled" ? "bg-danger" : "bg-warning"} text-uppercase">${booking.status || "pending"}</span>
                        </td>
                        <td>
                            <span class="badge ${booking.payment_status === "paid" ? "bg-success" : booking.payment_status === "pending" ? "bg-warning" : "bg-secondary"}">${booking.payment_status}</span>
                        </td>
                        <td class="fw-bold text-success">${price}</td>
                        <td>${booking.assigned_mechanic_email || "Pending"}</td>
                        <td>
                            <div class="d-flex flex-wrap">
                                ${actionBtn}
                            </div>
                        </td>
                    </tr>
                `;
                tbody.innerHTML += row;
            });
        } else {
            tbody.innerHTML = '<tr><td colspan="9" class="text-center text-muted">No booking orders found. Use the Book Service tab to start.</td></tr>';
        }

        // Set counts
        const actEl = document.getElementById("activeCount");
        const compEl = document.getElementById("completedCount");
        if (actEl) actEl.innerText = activeCount;
        if (compEl) compEl.innerText = completedCount;

        // Check for active service quotations
        if (data.bookings) {
            checkForPendingQuotes(data.bookings);
        }

    } catch (err) {
        console.error(err);
    }
}

let activeCustomerQuote = null;

async function checkForPendingQuotes(bookings) {
    const banner = document.getElementById("customerQuoteBanner");
    if (!banner) return;

    if (!bookings || bookings.length === 0) {
        banner.classList.add("d-none");
        return;
    }

    const activeBookings = bookings.filter(b => !["completed", "cancelled"].includes(b.status));
    let foundQuote = null;

    for (const b of activeBookings) {
        try {
            const res = await fetch(`${API_BASE}/api/customer/quotes/${b.id}`, { credentials: "include" });
            const qData = await res.json();
            if (qData.success && qData.active_quote) {
                const q = qData.active_quote;
                if (["sent", "approved", "payment_pending"].includes(q.status)) {
                    foundQuote = { quote: q, booking: b, fullData: qData };
                    break;
                }
            }
        } catch (e) {
            console.error(e);
        }
    }

    if (foundQuote) {
        activeCustomerQuote = foundQuote;
        const q = foundQuote.quote;
        const b = foundQuote.booking;

        banner.classList.remove("d-none");
        document.getElementById("quoteBannerTitle").innerText = `Service Estimate for Booking #${b.id}`;
        document.getElementById("quoteBannerSubtitle").innerText = `Mechanic (${b.assigned_mechanic_email || "Assigned"}) submitted an estimate for ${b.service_type.replace('_', ' ')} (${b.vehicle_type}).`;
        document.getElementById("quoteBannerTotal").innerText = `₹${q.total_amount.toFixed(2)}`;

        // Item preview
        let previewHtml = '<div class="row g-2">';
        if (q.items && q.items.length > 0) {
            q.items.forEach(it => {
                previewHtml += `
                    <div class="col-md-4 col-sm-6">
                        <div class="p-2 rounded" style="background: rgba(255,255,255,0.03); border: 1px solid var(--border);">
                            <div class="d-flex justify-content-between">
                                <strong class="text-light small text-truncate">${it.description}</strong>
                                <span class="text-success small fw-bold">₹${it.total.toFixed(2)}</span>
                            </div>
                            <small class="text-muted">${it.category} × ${it.quantity}</small>
                        </div>
                    </div>
                `;
            });
        }
        previewHtml += '</div>';
        document.getElementById("quoteBannerItemsPreview").innerHTML = previewHtml;

        document.getElementById("viewQuoteDetailsBtn").onclick = () => {
            openCustomerQuoteModal(b.id, q, b);
        };
        document.getElementById("rejectQuoteBtn").onclick = () => {
            rejectCustomerQuote(q.id, b.id);
        };
        const approveBtn = document.getElementById("approveAndPayQuoteBtn");
        approveBtn.innerHTML = `<i class="fa-solid fa-credit-card me-2"></i> Approve & Pay ₹${q.total_amount.toFixed(2)}`;
        approveBtn.onclick = () => {
            approveAndPayCustomerQuote(q.id, b.id);
        };
    } else {
        activeCustomerQuote = null;
        banner.classList.add("d-none");
    }
}

async function checkAndOpenQuoteModal(bookingId) {
    openCustomerQuoteModal(bookingId);
}

async function openCustomerQuoteModal(bookingId, quote = null, booking = null) {
    if (!quote) {
        try {
            const res = await fetch(`${API_BASE}/api/customer/quotes/${bookingId}`, { credentials: "include" });
            const data = await res.json();
            if (data.success && data.active_quote) {
                quote = data.active_quote;
                booking = data.booking;
            } else {
                showToast("No quotation available for this booking yet", "info");
                return;
            }
        } catch (e) {
            showToast("Failed to fetch quotation details", "danger");
            return;
        }
    }

    document.getElementById("quoteModalBookingId").innerText = `#${bookingId}`;
    document.getElementById("quoteModalMechanic").innerText = (booking && booking.assigned_mechanic_email) || quote.mechanic_email || "Assigned Mechanic";
    document.getElementById("quoteModalService").innerText = booking ? `${booking.service_type.replace('_', ' ')} (${booking.vehicle_type})` : "Service";
    
    const statusBadge = document.getElementById("quoteModalStatus");
    statusBadge.innerText = quote.status.replace('_', ' ').toUpperCase();
    if (quote.status === "paid") statusBadge.className = "badge bg-success text-uppercase";
    else if (quote.status === "approved") statusBadge.className = "badge bg-info text-uppercase";
    else if (quote.status === "rejected") statusBadge.className = "badge bg-danger text-uppercase";
    else statusBadge.className = "badge bg-warning text-uppercase";

    // Populate line items
    const tbody = document.getElementById("quoteModalTableBody");
    tbody.innerHTML = "";
    if (quote.items && quote.items.length > 0) {
        quote.items.forEach(it => {
            tbody.innerHTML += `
                <tr>
                    <td class="fw-semibold text-light">${it.description}</td>
                    <td><span class="badge bg-secondary">${it.category}</span></td>
                    <td class="text-center">${it.quantity}</td>
                    <td class="text-end">₹${it.unit_price.toFixed(2)}</td>
                    <td class="text-end fw-bold text-success">₹${it.total.toFixed(2)}</td>
                </tr>
            `;
        });
    } else {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">No items in quotation.</td></tr>';
    }

    document.getElementById("quoteModalParts").innerText = `₹${(quote.parts_amount || 0).toFixed(2)}`;
    document.getElementById("quoteModalLabour").innerText = `₹${(quote.labour_amount || 0).toFixed(2)}`;
    document.getElementById("quoteModalInspection").innerText = `₹${(quote.inspection_amount || 0).toFixed(2)}`;
    document.getElementById("quoteModalTotal").innerText = `₹${quote.total_amount.toFixed(2)}`;

    const notesWrapper = document.getElementById("quoteModalNotesWrapper");
    if (quote.mechanic_notes) {
        notesWrapper.classList.remove("d-none");
        document.getElementById("quoteModalNotes").innerText = quote.mechanic_notes;
    } else {
        notesWrapper.classList.add("d-none");
    }

    // Modal action buttons
    const rejectBtn = document.getElementById("modalRejectQuoteBtn");
    const approveBtn = document.getElementById("modalApproveQuoteBtn");

    if (quote.status === "paid") {
        rejectBtn.classList.add("d-none");
        approveBtn.classList.add("d-none");
    } else if (quote.status === "rejected") {
        rejectBtn.classList.add("d-none");
        approveBtn.classList.remove("d-none");
        approveBtn.innerHTML = `<i class="fa-solid fa-credit-card me-2"></i>Approve & Pay ₹${quote.total_amount.toFixed(2)}`;
        approveBtn.onclick = () => {
            const modalEl = document.getElementById("customerQuoteModal");
            const modal = bootstrap.Modal.getInstance(modalEl);
            if (modal) modal.hide();
            approveAndPayCustomerQuote(quote.id, bookingId);
        };
    } else {
        rejectBtn.classList.remove("d-none");
        approveBtn.classList.remove("d-none");
        rejectBtn.onclick = () => {
            const modalEl = document.getElementById("customerQuoteModal");
            const modal = bootstrap.Modal.getInstance(modalEl);
            if (modal) modal.hide();
            rejectCustomerQuote(quote.id, bookingId);
        };
        approveBtn.innerHTML = `<i class="fa-solid fa-credit-card me-2"></i>Approve & Pay ₹${quote.total_amount.toFixed(2)}`;
        approveBtn.onclick = () => {
            const modalEl = document.getElementById("customerQuoteModal");
            const modal = bootstrap.Modal.getInstance(modalEl);
            if (modal) modal.hide();
            approveAndPayCustomerQuote(quote.id, bookingId);
        };
    }

    const modalEl = document.getElementById("customerQuoteModal");
    if (modalEl) {
        const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
        modal.show();
    }
}

async function rejectCustomerQuote(quoteId, bookingId) {
    if (!confirm("Are you sure you want to reject this service estimate? Your mechanic will be informed.")) return;

    try {
        const res = await fetch(`${API_BASE}/api/customer/quotes/${quoteId}/reject`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" }
        });
        const data = await res.json();
        if (data.success) {
            showToast("Quotation rejected. Mechanic has been informed.", "info");
            document.getElementById("customerQuoteBanner").classList.add("d-none");
            loadMyBookingsHistory();
        } else {
            showToast(data.message || "Failed to reject quotation", "danger");
        }
    } catch (e) {
        showToast("Connection error while rejecting quote", "danger");
    }
}

async function approveAndPayCustomerQuote(quoteId, bookingId) {
    try {
        // Create server-side order with quote_id
        const orderRes = await fetch(`${API_BASE}/api/payments/create-order`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                booking_id: bookingId,
                quote_id: quoteId
            })
        });
        const orderData = await orderRes.json();

        if (!orderData.success) {
            showToast(orderData.message || "Could not initialize payment for quote", "danger");
            return;
        }

        // Launch Razorpay Checkout with server-validated amount
        const options = {
            key: orderData.key_id,
            amount: orderData.amount,
            currency: orderData.currency,
            name: "Vehicle Trouble Ltd",
            description: `Quote Payment for Booking #${bookingId}`,
            order_id: orderData.order_id,
            handler: async function (response) {
                try {
                    const verifyRes = await fetch(`${API_BASE}/api/payments/verify`, {
                        method: "POST",
                        credentials: "include",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                            booking_id: bookingId,
                            razorpay_order_id: response.razorpay_order_id,
                            razorpay_payment_id: response.razorpay_payment_id,
                            razorpay_signature: response.razorpay_signature
                        })
                    });
                    const verifyData = await verifyRes.json();

                    if (verifyData.success) {
                        showToast("Payment verified successfully! Your mechanic has been notified to proceed with service.", "success");
                        const banner = document.getElementById("customerQuoteBanner");
                        if (banner) banner.classList.add("d-none");
                        const paySec = document.getElementById("paymentSection");
                        if (paySec) paySec.classList.add("d-none");

                        loadMyBookingsHistory();
                        loadNotificationsFeed();
                    } else {
                        showToast(verifyData.message || "Payment signature verification failed", "danger");
                    }
                } catch (err) {
                    console.error("Signature verification error:", err);
                    showToast("Failed to verify transaction signature", "danger");
                }
            },
            prefill: {
                name: (orderData.booking && orderData.booking.customer_name) || "",
                email: (orderData.booking && orderData.booking.customer_email) || ""
            },
            theme: { color: "#6366f1" }
        };

        const rzp = new Razorpay(options);
        rzp.open();

    } catch (err) {
        console.error("Payment initiation error:", err);
        showToast("Unable to start payment checkout", "danger");
    }
}

// Cancel booking request
async function cancelBookingOrder(id) {
    if (!confirm("Are you sure you want to cancel this booking?")) return;
    try {
        const res = await fetch(`${API_BASE}/api/bookings/cancel/${id}`, { method: "POST" });
        const data = await res.json();
        if (data.success) {
            showToast("Booking cancelled successfully", "success");
            loadMyBookingsHistory();
            if (trackingInterval) {
                clearInterval(trackingInterval);
                document.getElementById("liveTrackerCard").classList.add("d-none");
            }
        } else {
            showToast(data.message || "Failed to cancel booking", "danger");
        }
    } catch (err) {
        showToast("Connection to booking cancellation failed", "danger");
    }
}

// Open Review Ratings Modal
function openReviewRatingModal(bookingId) {
    document.getElementById("revBookingId").value = bookingId;
    const modal = new bootstrap.Modal(document.getElementById("reviewModal"));
    modal.show();
}

// Dynamic Booking tracking interval
function startActiveJobTracking(bookingId) {
    const card = document.getElementById("liveTrackerCard");
    card.classList.remove("d-none");

    // Scroll to tracker card
    card.scrollIntoView({ behavior: 'smooth' });

    // Initialize leaflet tracker map if not present
    if (!trackMap) {
        trackMap = L.map("trackMap").setView(hyderabadCoords, 14);
        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
            attribution: "© OpenStreetMap contributors"
        }).addTo(trackMap);
    }

    if (trackingInterval) clearInterval(trackingInterval);
    
    // Set immediate run and setup 5 seconds poll
    pollTrackingData(bookingId);
    trackingInterval = setInterval(() => pollTrackingData(bookingId), 5000);

    // Cancel dynamic button setup
    document.getElementById("cancelTrackedBtn").onclick = () => {
        cancelBookingOrder(bookingId);
    };
}

async function pollTrackingData(bookingId) {
    try {
        const res = await fetch(`${API_BASE}/api/bookings/track/${bookingId}`);
        const data = await res.json();

        if (data.success && data.tracking) {
            const track = data.tracking;
            
            // Set dynamic card stats
            document.getElementById("trackStatus").innerText = track.status;
            document.getElementById("trackDist").innerText = track.distance_km ? `${track.distance_km} km` : "calculating...";
            document.getElementById("trackEta").innerText = track.eta_mins ? `${track.eta_mins} mins` : "estimating...";

            if (["completed", "cancelled"].includes(track.status)) {
                clearInterval(trackingInterval);
                document.getElementById("liveTrackerCard").classList.add("d-none");
                showToast(`Job is ${track.status}. Tracking closed.`, "info");
                loadMyBookingsHistory();
                return;
            }

            // Customer Lat Lng
            const custLat = track.customer_location.lat;
            const custLng = track.customer_location.lng;

            if (custLat && custLng) {
                if (trackCustomerMarker) trackMap.removeLayer(trackCustomerMarker);
                
                trackCustomerMarker = L.marker([custLat, custLng]).addTo(trackMap)
                    .bindPopup("Your Location Pinned")
                    .openPopup();
            }

            // Mechanic Location
            if (track.mechanic) {
                document.getElementById("trackMechName").innerText = track.mechanic.name;
                document.getElementById("mechCallLink").href = `tel:${track.mechanic.phone}`;
                
                const mechLat = track.mechanic.lat;
                const mechLng = track.mechanic.lng;

                if (mechLat && mechLng) {
                    if (trackMechanicMarker) trackMap.removeLayer(trackMechanicMarker);
                    
                    const mechIcon = L.icon({
                        iconUrl: 'https://cdn-icons-png.flaticon.com/512/1048/1048313.png', // wrench/mechanic pin icon
                        iconSize: [35, 35],
                        iconAnchor: [17, 35]
                    });

                    trackMechanicMarker = L.marker([mechLat, mechLng], { icon: mechIcon }).addTo(trackMap)
                        .bindPopup(`${track.mechanic.name} (Mechanic)`);

                    // Fit map bounds to encompass both customer and mechanic
                    const group = new L.featureGroup([trackCustomerMarker, trackMechanicMarker]);
                    trackMap.fitBounds(group.getBounds().pad(0.15));
                }
            } else {
                document.getElementById("trackMechName").innerText = "Finding Mechanic...";
                document.getElementById("mechCallLink").removeAttribute("href");
                if (custLat && custLng) {
                    trackMap.setView([custLat, custLng], 14);
                }
            }
        }
    } catch (err) {
        console.error("Tracking poll failed:", err);
    }
}

// Razorpay Order Creation & Checkout process
async function startRazorpayCheckout(bookingId) {
    try {
        const orderRes = await fetch(`${API_BASE}/api/payments/create-order`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ booking_id: bookingId })
        });
        const orderData = await orderRes.json();

        if (!orderData.success) {
            showToast(orderData.message || "Razorpay order creation failed", "danger");
            return;
        }

        const options = {
            key: orderData.key_id,
            amount: orderData.amount,
            currency: orderData.currency,
            name: "Vehicle Trouble Ltd",
            description: `Payment for booking order #${bookingId}`,
            order_id: orderData.order_id,
            handler: async function (response) {
                try {
                    const verifyRes = await fetch(`${API_BASE}/api/payments/verify`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                            booking_id: bookingId,
                            razorpay_order_id: response.razorpay_order_id,
                            razorpay_payment_id: response.razorpay_payment_id,
                            razorpay_signature: response.razorpay_signature
                        })
                    });
                    const verifyData = await verifyRes.json();
                    
                    if (verifyData.success) {
                        showToast("Payment verified successfully!", "success");
                        document.getElementById("paymentSection").classList.add("d-none");
                        document.getElementById("bookingForm").reset();
                        loadMyBookingsHistory();
                        loadActiveSubscription();
                        document.getElementById("history-tab").click();
                    } else {
                        showToast(verifyData.message || "Payment signature mismatch", "danger");
                    }
                } catch (err) {
                    console.error(err);
                    showToast("Failed to verify transaction signature", "danger");
                }
            },
            prefill: {
                name: orderData.booking.customer_name || "",
                email: orderData.booking.customer_email || ""
            },
            theme: { color: "#6366f1" }
        };

        const rzp = new Razorpay(options);
        rzp.open();
    } catch (err) {
        console.error(err);
        showToast("Unable to initialize Razorpay gateway checkout", "danger");
    }
}

// client-side Invoice PDF generator window popup printing
function printInvoicePDF(bookingId) {
    const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));
    
    // Fetch booking details
    fetch(`${API_BASE}/api/bookings/${encodeURIComponent(user.email)}`)
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                const booking = data.bookings.find(b => b.id === bookingId);
                if (!booking) return;

                const price = booking.amount ? (booking.amount / 100).toFixed(2) : "0.00";
                
                // Open new browser printable receipt popup
                const printWindow = window.open("", "_blank", "width=800,height=600");
                printWindow.document.write(`
                    <html>
                    <head>
                        <title>Invoice #${booking.id} - Vehicle Trouble</title>
                        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
                        <style>
                            body { font-family: 'Segoe UI', Arial, sans-serif; padding: 40px; }
                            .invoice-header { border-bottom: 2px solid #6366f1; padding-bottom: 20px; margin-bottom: 30px; }
                        </style>
                    </head>
                    <body>
                        <div class="container">
                            <div class="d-flex justify-content-between invoice-header">
                                <div>
                                    <h2 class="fw-bold text-primary">VEHICLE TROUBLE</h2>
                                    <p class="text-muted">On-Demand Roadside Assistance & Services<br>Hyderabad, Telangana, India</p>
                                </div>
                                <div class="text-end">
                                    <h3 class="fw-bold">INVOICE</h3>
                                    <p class="text-muted">Invoice #: VT-${booking.id}<br>Date: ${new Date(booking.created_at).toLocaleDateString()}</p>
                                </div>
                            </div>
                            
                            <div class="row mb-4">
                                <div class="col-6">
                                    <h5 class="fw-bold">Billed To:</h5>
                                    <p>${booking.customer_name}<br>Email: ${booking.customer_email}</p>
                                </div>
                                <div class="col-6 text-end">
                                    <h5 class="fw-bold">Service Details:</h5>
                                    <p>Vehicle: ${booking.vehicle_type}<br>Assigned Mechanic: ${booking.assigned_mechanic_email || "N/A"}</p>
                                </div>
                            </div>
                            
                            <table class="table table-bordered my-4">
                                <thead class="table-light">
                                    <tr>
                                        <th>Description</th>
                                        <th class="text-end">Rate</th>
                                        <th class="text-end">Total</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    <tr>
                                        <td>
                                            <span class="text-capitalize fw-bold">${booking.service_type.replace('_', ' ')} Service</span><br>
                                            <small class="text-muted">Location: ${booking.location}</small>
                                        </td>
                                        <td class="text-end">₹${price}</td>
                                        <td class="text-end">₹${price}</td>
                                    </tr>
                                    <tr>
                                        <td colspan="2" class="text-end fw-bold">Grand Total:</td>
                                        <td class="text-end fw-bold text-success">₹${price}</td>
                                    </tr>
                                </tbody>
                            </table>
                            
                            <div class="mt-5 text-center text-muted small">
                                <p>Thank you for booking with Vehicle Trouble! Your safety is our priority.</p>
                                <p>This is a computer generated invoice and requires no physical signature.</p>
                            </div>
                        </div>
                        <script>
                            window.onload = function() {
                                window.print();
                                window.close();
                            }
                        </script>
                    </body>
                    </html>
                `);
                printWindow.document.close();
            }
        });
}
