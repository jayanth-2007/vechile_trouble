const hyderabadCoords = [17.385, 78.4867];
let map = null;
let marker = null;

// Initialize booking location selector map
if (document.getElementById("map")) {
    map = L.map("map").setView(hyderabadCoords, 12);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: "© OpenStreetMap contributors"
    }).addTo(map);

    map.on("click", function (e) {
        setLocation(e.latlng.lat, e.latlng.lng);
    });
}

// Function to fetch human-readable address from coordinates (Reverse Geocoding)
async function reverseGeocode(lat, lng) {
    try {
        const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${lat}&lon=${lng}`, {
            headers: {
                "Accept-Language": "en"
            }
        });
        const data = await response.json();
        return data.display_name || `Lat: ${lat.toFixed(6)}, Lng: ${lng.toFixed(6)}`;
    } catch (err) {
        console.error("Reverse geocoding failed:", err);
        return `Lat: ${lat.toFixed(6)}, Lng: ${lng.toFixed(6)}`;
    }
}

async function setLocation(lat, lng, label = null) {
    const latFixed = Number(lat).toFixed(7);
    const lngFixed = Number(lng).toFixed(7);

    const latEl = document.getElementById("latitude");
    const lngEl = document.getElementById("longitude");
    const locEl = document.getElementById("location");

    if (latEl) latEl.value = latFixed;
    if (lngEl) lngEl.value = lngFixed;
    
    if (locEl) {
        locEl.value = label || "Fetching address details...";
        if (!label) {
            const address = await reverseGeocode(lat, lng);
            locEl.value = address;
        }
    }

    if (marker && map) {
        map.removeLayer(marker);
    }

    if (map) {
        marker = L.marker([lat, lng]).addTo(map)
            .bindPopup("Selected location")
            .openPopup();
        map.setView([lat, lng], 15);
    }
}

// Live Location Button handler
const liveLocationBtn = document.getElementById("liveLocationBtn");
if (liveLocationBtn) {
    liveLocationBtn.addEventListener("click", function () {
        if (!navigator.geolocation) {
            showToast("Geolocation is not supported by your browser.", "danger");
            return;
        }

        liveLocationBtn.disabled = true;
        const origText = liveLocationBtn.innerHTML;
        liveLocationBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i>Locating...';

        navigator.geolocation.getCurrentPosition(
            async function (position) {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                
                const address = await reverseGeocode(lat, lng);
                await setLocation(lat, lng, address);
                
                liveLocationBtn.disabled = false;
                liveLocationBtn.innerHTML = origText;
                showToast("Location pinned successfully!", "success");
            },
            function (error) {
                console.error("Geolocation error:", error);
                liveLocationBtn.disabled = false;
                liveLocationBtn.innerHTML = origText;
                showToast("Unable to fetch live location automatically.", "warning");
                // Fallback to Hyderabad Center
                setLocation(hyderabadCoords[0], hyderabadCoords[1]);
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 0
            }
        );
    });
}