import api from "./api";

export async function uploadDocument(datasetId: string, file: File) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post(`/api/v1/datasets/${datasetId}/documents`, formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return response.data;
}

export async function listDocuments(datasetId: string) {
  const response = await api.get(`/api/v1/datasets/${datasetId}/documents`);
  return response.data;
}
