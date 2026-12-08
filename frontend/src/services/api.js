import { auth } from "../firebase";
const API_URL = "https://rag-agent-l74e.onrender.com";

// =====================================
// GET FIREBASE AUTH TOKEN
// =====================================

async function getAuthHeaders(json = false) {
  const user = auth.currentUser;

  if (!user) {
    throw new Error("Please sign in to continue.");
  }

  const token = await user.getIdToken();

  const headers = {
    Authorization: `Bearer ${token}`,
  };

  if (json) {
    headers["Content-Type"] = "application/json";
  }

  return headers;
}

// =====================================
// ASK QUESTION
// =====================================

export async function askQuestion(question, history = [], signal) {
  const headers = await getAuthHeaders(true);

  const response = await fetch(`${API_URL}/ask`, {
    method: "POST",
    headers,
    signal,
    body: JSON.stringify({
      question,
      history,
    }),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Something went wrong.");
  }

  return data;
}

// Backward compatibility for existing imports
export const askAgent = askQuestion;

// =====================================
// CHECK API HEALTH
// =====================================

export async function checkApiHealth() {
  const response = await fetch(`${API_URL}/health`);

  if (!response.ok) {
    throw new Error("Backend is unavailable.");
  }

  return await response.json();
}

// =====================================
// UPLOAD PDF
// =====================================

export async function uploadPDF(file) {
  const headers = await getAuthHeaders();

  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_URL}/upload`, {
    method: "POST",
    headers,
    body: formData,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "PDF upload failed.");
  }

  return data;
}

// =====================================
// GET DOCUMENTS
// =====================================

export async function getDocuments() {
  const headers = await getAuthHeaders();

  const response = await fetch(`${API_URL}/documents`, {
    headers,
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Could not load documents.");
  }

  return data;
}

// =====================================
// DELETE PDF
// =====================================

export async function deleteDocument(fileHash) {
  const headers = await getAuthHeaders();

  const response = await fetch(
    `${API_URL}/documents/${encodeURIComponent(fileHash)}`,
    {
      method: "DELETE",
      headers,
    },
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Could not delete document.");
  }

  return data;
}
