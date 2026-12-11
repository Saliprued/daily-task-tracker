const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8081";

export async function request(path, method = "GET", data) {
  let response;

  try {
    response = await fetch(`${API_URL}${path}`, {
     method,
      ...(data !== undefined && {
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      }),
    });
  } catch {
    throw new Error("Could not connect to the planner. Check the connection and try again.");
  }

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(
      typeof error.detail === "string"
        ? error.detail
        : "Could not complete the request.",
    );
  }

  return response.json();
}