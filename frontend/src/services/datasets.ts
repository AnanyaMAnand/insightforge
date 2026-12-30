import api from "./api";

export async function uploadDataset(
  file: File
) {

  const formData =
    new FormData();

  formData.append(
    "file",
    file
  );

  const response =
    await api.post(
      "/api/v1/upload",
      formData,
      {
        headers: {
          "Content-Type":
            "multipart/form-data",
        }
      }
    );

  return response.data;
}


export async function getDatasets() {

  const response =
    await api.get(
      "/api/v1/datasets"
    );

  return response.data;
}


export async function getDataset(
  datasetId: string
) {

  const response =
    await api.get(
      `/api/v1/datasets/${datasetId}`
    );

  return response.data;
}

export async function analyzeDataset(
  datasetId: string
) {
  const started = await api.post(
    `/api/v1/datasets/${datasetId}/analyze`
  );
  if (started.data.status === "completed") return started.data;

  const deadline = Date.now() + 10 * 60 * 1000;
  while (Date.now() < deadline) {
    await new Promise(resolve => window.setTimeout(resolve, 2000));
    const status = await api.get(`/api/v1/datasets/${datasetId}/status`);
    if (status.data.status === "completed") {
      return { analysis_id: status.data.analysis_id, status: status.data.status };
    }
    if (status.data.status === "failed") {
      throw new Error(status.data.error || "Analysis failed.");
    }
  }
  throw new Error("Analysis is still running. Check the dataset status and retry later.");
}
