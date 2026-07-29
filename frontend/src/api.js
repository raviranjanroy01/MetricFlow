export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL?.trim() || ""
).replace(/\/$/, "");

export const GOOGLE_LOGIN_CONFIGURED = Boolean(
  import.meta.env.VITE_GOOGLE_CLIENT_ID?.trim(),
);

export const getAuthToken = () => window.localStorage.getItem("metricflowToken");

export const getStoredUser = () => {
  try {
    return JSON.parse(window.localStorage.getItem("metricflowUser"));
  } catch {
    return null;
  }
};

export const storeSession = ({ access_token: accessToken, user }) => {
  if (!accessToken || !user?.email) {
    throw new Error("The server returned an invalid authentication response.");
  }
  window.localStorage.setItem("metricflowToken", accessToken);
  window.localStorage.setItem("metricflowUser", JSON.stringify(user));
};

export const updateStoredUser = (user) => {
  if (user?.email) {
    window.localStorage.setItem("metricflowUser", JSON.stringify(user));
  }
};

export const clearSession = () => {
  window.localStorage.removeItem("metricflowToken");
  window.localStorage.removeItem("metricflowUser");
};

export const apiFetch = async (path, options = {}, authenticate = false) => {
  if (!API_BASE_URL) {
    throw new Error("VITE_API_BASE_URL is missing from frontend/.env.");
  }
  const headers = new Headers(options.headers || {});
  if (authenticate) {
    const token = getAuthToken();
    if (!token) {
      throw new Error("Please log in to continue.");
    }
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  if (authenticate && response.status === 401) {
    clearSession();
  }
  return response;
};

export const readApiError = async (response, fallback) => {
  try {
    const data = await response.json();
    if (Array.isArray(data.detail)) {
      return data.detail.map((item) => item.msg).join(" ");
    }
    return data.detail || data.message || fallback;
  } catch {
    return fallback;
  }
};
