const bookingForm = document.getElementById("bookingForm");
const paymentSection = document.getElementById("paymentSection");
const payNowBtn = document.getElementById("payNowBtn");
const bookingMsg = document.getElementById("bookingMsg");

const serviceTypeEl = document.getElementById("serviceType");
const fuelSection = document.getElementById("fuelSection");
const carWashSection = document.getElementById("carWashSection");
const fuelTypeEl = document.getElementById("fuelType");
const litresEl = document.getElementById("litres");
const subscriptionTypeEl = document.getElementById("subscriptionType");
const pricePreview = document.getElementById("pricePreview");

const bookingTabBtn = document.getElementById("bookingTabBtn");
const trackTabBtn = document.getElementById("trackTabBtn");
const bookingTab = document.getElementById("bookingTab");
const trackTab = document.getElementById("trackTab");
const refreshBookingsBtn = document.getElementById("refreshBookingsBtn");
const myBookingsList = document.getElementById("myBookingsList");

let pendingBookingId = null;

function switchTab(tabName) {
  if (tabName === "booking") {
    bookingTab.classList.add("active");
    trackTab.classList.remove("active");
    bookingTabBtn.classList.add("active");
    trackTabBtn.classList.remove("active");
  } else {
    trackTab.classList.add("active");
    bookingTab.classList.remove("active");
    trackTabBtn.classList.add("active");
    bookingTabBtn.classList.remove("active");
    loadMyBookings();
  }
}

if (bookingTabBtn && trackTabBtn) {
  bookingTabBtn.addEventListener("click", () => switchTab("booking"));
  trackTabBtn.addEventListener("click", () => switchTab("track"));
}

if (refreshBookingsBtn) {
  refreshBookingsBtn.addEventListener("click", loadMyBookings);
}

function updateVisibleSections() {
  const serviceType = serviceTypeEl.value;

  fuelSection.style.display = serviceType === "refuel" ? "block" : "none";
  carWashSection.style.display = serviceType === "car_wash" ? "block" : "none";

  if (serviceType !== "refuel") {
    fuelTypeEl.value = "";
    litresEl.value = "";
  }

  if (serviceType !== "car_wash") {
    subscriptionTypeEl.value = "one_time";
  }

  updatePricePreview();
}

function updatePricePreview() {
  const serviceType = serviceTypeEl.value;
  let text = "";

  if (serviceType === "refuel") {
    const fuelType = fuelTypeEl.value;
    const litres = Number(litresEl.value || 0);

    if (fuelType && litres > 0) {
      const rate = fuelType === "petrol" ? 105 : 95;
      const total = litres * rate;
      text = `Estimated Price: ₹${total.toFixed(2)} (${litres}L × ₹${rate})`;
    }
  } else if (serviceType === "car_wash") {
    const subscriptionType = subscriptionTypeEl.value;

    if (subscriptionType === "one_time") {
      text = "Price: ₹199";
    } else if (subscriptionType === "weekly") {
      text = "Price: ₹699 (4 washes)";
    } else if (subscriptionType === "monthly") {
      text = "Price: ₹1299 (8 washes)";
    }
  }

  pricePreview.innerText = text;
}

async function loadMyBookings() {
  const user = JSON.parse(localStorage.getItem("vehicleTroubleUser"));

  if (!user || !user.email) {
    myBookingsList.innerHTML = "<p>Please login again.</p>";
    return;
  }

  try {
    const response = await fetch(`${API_BASE}/api/bookings/${encodeURIComponent(user.email)}`);
    const data = await response.json();

    if (!data.success || !data.bookings || data.bookings.length === 0) {
      myBookingsList.innerHTML = "<p>No bookings found.</p>";
      return;
    }

    myBookingsList.innerHTML = "";

    data.bookings.forEach((booking) => {
      const fuelInfo = booking.service_type === "refuel"
        ? `<p><strong>Fuel:</strong> ${booking.fuel_type || "-"} | <strong>Litres:</strong> ${booking.litres || "-"}</p>`
        : "";

      const subInfo = booking.service_type === "car_wash"
        ? `<p><strong>Plan:</strong> ${booking.subscription_type || "one_time"} | <strong>Remaining Washes:</strong> ${booking.remaining_washes ?? 0}</p>`
        : "";

      const card = `
        <div class="booking-card">
          <p><strong>Booking ID:</strong> ${booking.id}</p>
          <p><strong>Service:</strong> ${booking.service_type}</p>
          <p><strong>Vehicle:</strong> ${booking.vehicle_type}</p>
          <p><strong>Location:</strong> ${booking.location}</p>
          <p><strong>Status:</strong> ${booking.status || "pending"}</p>
          <p><strong>Payment:</strong> ${booking.payment_status || "not_required"}</p>
          <p><strong>Assigned Mechanic:</strong> ${booking.assigned_mechanic_email || "Not assigned yet"}</p>
          <p><strong>Issue:</strong> ${booking.issue_text || "-"}</p>
          ${fuelInfo}
          ${subInfo}
        </div>
      `;
      myBookingsList.innerHTML += card;
    });
  } catch (error) {
    console.error("Load bookings error:", error);
    myBookingsList.innerHTML = "<p>Failed to load bookings.</p>";
  }
}

if (serviceTypeEl) serviceTypeEl.addEventListener("change", updateVisibleSections);
if (fuelTypeEl) fuelTypeEl.addEventListener("change", updatePricePreview);
if (litresEl) litresEl.addEventListener("input", updatePricePreview);
if (subscriptionTypeEl) subscriptionTypeEl.addEventListener("change", updatePricePreview);

if (bookingForm) {
  bookingForm.addEventListener("submit", async function (e) {
    e.preventDefault();

    const customerName = document.getElementById("customerName").value.trim();
    const customerEmail = document.getElementById("customerEmail").value.trim();
    const serviceType = serviceTypeEl.value;
    const vehicleType = document.getElementById("vehicleType").value;
    const location = document.getElementById("location").value.trim();
    const latitude = document.getElementById("latitude").value.trim();
    const longitude = document.getElementById("longitude").value.trim();
    const issueText = document.getElementById("issueText").value.trim();

    const fuelType = fuelTypeEl ? fuelTypeEl.value : "";
    let litres = null;

if (serviceType === "refuel") {
  litres = litresEl.value ? Number(litresEl.value) : null;
}
    const subscriptionType = subscriptionTypeEl ? subscriptionTypeEl.value : "one_time";

    if (!customerName || !customerEmail) {
      alert("Customer details missing");
      return;
    }

    if (!serviceType) {
      alert("Please select a service");
      return;
    }

    if (!vehicleType) {
      alert("Please select vehicle type");
      return;
    }

    if (!location || !latitude || !longitude) {
      alert("Please select location on map or use live location");
      return;
    }

    if (serviceType === "refuel") {
      if (!fuelType) {
        alert("Please select fuel type");
        return;
      }

      if (!litres || Number(litres) <= 0) {
        alert("Please enter litres needed");
        return;
      }
    }

    try {
      const response = await fetch(`${API_BASE}/api/bookings`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          customer_name: customerName,
          customer_email: customerEmail,
          service_type: serviceType,
          vehicle_type: vehicleType,
          location,
          latitude,
          longitude,
          issue_text: issueText,
          fuel_type: fuelType,
          litres: litres,
          subscription_type: subscriptionType
        })
      });

      const data = await response.json();

      if (bookingMsg) {
        bookingMsg.innerText = data.message || "";
      }

      if (!data.success) return;

      if (data.payment_status === "pending") {
        pendingBookingId = data.booking_id;
        paymentSection.style.display = "block";
        bookingMsg.innerText = `Booking created successfully. Amount: ₹${(data.amount / 100).toFixed(2)}. Click Pay Now to continue.`;
      } else {
        paymentSection.style.display = "none";
        pendingBookingId = null;
        alert("Booking created successfully.");
        resetBookingForm();
        loadMyBookings();
      }
    } catch (error) {
      console.error("Booking error:", error);
      bookingMsg.innerText = "Server error while creating booking";
    }
  });
}

if (payNowBtn) {
  payNowBtn.addEventListener("click", async function () {
    if (!pendingBookingId) {
      alert("No pending booking found.");
      return;
    }
    await startRazorpayPayment(pendingBookingId);
  });
}

function resetBookingForm() {
  serviceTypeEl.value = "";
  document.getElementById("vehicleType").value = "";
  document.getElementById("location").value = "";
  document.getElementById("latitude").value = "";
  document.getElementById("longitude").value = "";
  document.getElementById("issueText").value = "";

  if (fuelTypeEl) fuelTypeEl.value = "";
  if (litresEl) litresEl.value = "";
  if (subscriptionTypeEl) subscriptionTypeEl.value = "one_time";

  paymentSection.style.display = "none";
  pendingBookingId = null;
  updateVisibleSections();
}

async function startRazorpayPayment(bookingId) {
  try {
    const orderRes = await fetch(`${API_BASE}/api/payments/create-order`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ booking_id: bookingId })
    });

    const orderData = await orderRes.json();

    if (!orderData.success) {
      alert(orderData.message || "Failed to create payment order");
      return;
    }

    const options = {
      key: orderData.key_id,
      amount: orderData.amount,
      currency: orderData.currency,
      name: "Vehicle Trouble",
      description: `${orderData.booking.service_type} booking payment`,
      order_id: orderData.order_id,
      handler: async function (response) {
        const verifyRes = await fetch(`${API_BASE}/api/payments/verify`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            booking_id: bookingId,
            razorpay_order_id: response.razorpay_order_id,
            razorpay_payment_id: response.razorpay_payment_id,
            razorpay_signature: response.razorpay_signature
          })
        });

        const verifyData = await verifyRes.json();

        if (verifyData.success) {
          alert("Payment successful and verified");
          resetBookingForm();
          bookingMsg.innerText = "Payment completed successfully.";
          loadMyBookings();
          switchTab("track");
        } else {
          alert(verifyData.message || "Payment verification failed");
        }
      },
      prefill: {
        name: orderData.booking.customer_name || "",
        email: orderData.booking.customer_email || ""
      },
      theme: {
        color: "#111827"
      }
    };

    const rzp = new Razorpay(options);
    rzp.open();
  } catch (error) {
    console.error("Payment error:", error);
    alert("Failed to start payment");
  }
}
document
.querySelectorAll(".service-card")
.forEach(card=>{

card.addEventListener(
"click",
()=>{

document
.querySelectorAll(".service-card")
.forEach(c=>
c.classList.remove("selected")
);

card.classList.add("selected");

document
.getElementById("serviceType")
.value=
card.dataset.service;

updateVisibleSections();

});
});
updateVisibleSections();