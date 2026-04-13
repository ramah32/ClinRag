// src/api/clinical.js

const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

/**
 * Generic request handler
 */
async function request(endpoint, method = "GET", data = null) {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method,
      headers: {
        "Content-Type": "application/json",
      },
      body: data ? JSON.stringify(data) : null,
    });

    const contentType = response.headers.get("content-type");

    let responseData;

    if (contentType && contentType.includes("application/json")) {
      responseData = await response.json();
    } else {
      responseData = await response.text();
    }

    if (!response.ok) {
      throw new Error(
        responseData?.detail ||
        responseData ||
        "API request failed"
      );
    }

    return responseData;

  } catch (error) {
    console.error("API Error:", error);
    throw error;
  }
}

//////////////////////////////////////////////////////////
// AI ANALYSIS
//////////////////////////////////////////////////////////

export async function runClinicalCheck({
  patient_id,
  symptoms,
  diagnosis,
  proposed_medications,
}) {
  return request("/ai/analyze", "POST", {
    patient_id,
    symptoms,
    diagnosis,
    proposed_medications,
  });
}

//////////////////////////////////////////////////////////
// 👤 PATIENT ENDPOINTS (optional but useful)
//////////////////////////////////////////////////////////

export async function getPatient(patientId) {
  return request(`/patients/${patientId}`, "GET");
}

export async function createPatient(data) {
  return request("/patients", "POST", data);
}

export async function addCondition(patientId, condition) {
  return request(`/patients/${patientId}/conditions`, "POST", condition);
}

export async function addMedication(patientId, medication) {
  return request(`/patients/${patientId}/medications`, "POST", medication);
}

//////////////////////////////////////////////////////////
// 🧪 HEALTH / ROOT
//////////////////////////////////////////////////////////

export async function checkHealth() {
  return request("/", "GET");
}