import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

export async function analyzeClaim({ claimText, claimUrl, imageFile }) {
  const formData = new FormData();
  if (claimText) formData.append("claim_text", claimText);
  if (claimUrl) formData.append("claim_url", claimUrl);
  if (imageFile) formData.append("image", imageFile);

  const response = await axios.post(`${API_BASE_URL}/claims/analyze`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
    timeout: 60000,
  });
  return response.data;
}
