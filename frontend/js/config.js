// Render Static Site clients call the deployed Flask API over HTTPS. Keeping
// this absolute URL avoids local-host and mixed-content calls after deployment.
const API_BASE = "https://vechile-trouble.onrender.com";

// auth_bp is registered without a url_prefix; its Flask login route is POST
// /api/login. Do not add an auth blueprint prefix to this endpoint.
const LOGIN_API_URL = `${API_BASE}/api/login`;
