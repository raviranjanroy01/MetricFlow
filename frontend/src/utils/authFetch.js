export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:4000"
).replace(/\/$/, "");

export async function authFetch(url, options = {}) {
  const token = window.localStorage.getItem("metricflowToken");

  if (!token) {
    window.localStorage.removeItem("metricflowUser");
    window.location.assign("/login");
    throw new Error("Please log in to continue.");
  }

  const response = await fetch(url, {
    ...options,
    headers: {
      ...options.headers,
      Authorization: `Bearer ${token}`,
    },
  });

  if (response.status === 401) {
    window.localStorage.removeItem("metricflowUser");
    window.localStorage.removeItem("metricflowToken");
    window.location.assign("/login");
    throw new Error("Your session has expired. Please log in again.");
  }

  return response;
}
