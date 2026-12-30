import axios from "axios";

const api = axios.create({
  baseURL:
    import.meta.env
      .VITE_API_URL ??
    "",

  timeout: 60000,
  withCredentials: true,

  headers: {
    Accept:
      "application/json",
  },
});

api.interceptors.response.use(
  (response) =>
    response,

  (error) => {

    const detail =
      error.response?.data?.detail;

    if (detail) {
      if (Array.isArray(detail)) {
        const messages = detail
          .map((item) => item?.msg)
          .filter((message): message is string => typeof message === "string");
        return Promise.reject(
          new Error(messages.join(" ") || "The submitted information is invalid.")
        );
      }
      return Promise.reject(
        new Error(
          typeof detail === "string"
            ? detail
            : "The request could not be completed."
        )
      );
    }

    if (
      error.code ===
      "ECONNABORTED"
    ) {
      return Promise.reject(
        new Error(
          "The server took too long to respond."
        )
      );
    }

    return Promise.reject(
      new Error(
        "Unable to connect to InsightForge."
      )
    );
  }
);

export default api;
