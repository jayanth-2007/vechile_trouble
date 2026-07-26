const hyderabadCoords = [17.385, 78.4867];
const map = L.map("map").setView(hyderabadCoords, 12);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "© OpenStreetMap contributors"
}).addTo(map);

let marker = null;

function setLocation(lat, lng, label = null) {
  const latFixed = Number(lat).toFixed(7);
  const lngFixed = Number(lng).toFixed(7);

  document.getElementById("latitude").value = latFixed;
  document.getElementById("longitude").value = lngFixed;
  document.getElementById("location").value = label || `Lat: ${latFixed}, Lng: ${lngFixed}`;

  if (marker) {
    map.removeLayer(marker);
  }

  marker = L.marker([lat, lng]).addTo(map)
    .bindPopup("Selected location")
    .openPopup();

  map.setView([lat, lng], 15);
}

map.on("click", function (e) {
  setLocation(e.latlng.lat, e.latlng.lng);
});

const liveLocationBtn = document.getElementById("liveLocationBtn");

if (liveLocationBtn) {
  liveLocationBtn.addEventListener("click", function () {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser.");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      function (position) {
        const lat = position.coords.latitude;
        const lng = position.coords.longitude;
        setLocation(lat, lng, "Live location selected");
      },
      function (error) {
        console.error("Geolocation error:", error);
        alert("Unable to fetch live location.");
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0
      }
    );
  });
}