import { useState } from "react";

export default function PatientForm({ onSubmit }) {
  const [patientId, setPatientId] = useState("");
  const [symptoms, setSymptoms] = useState("");
  const [diagnosis, setDiagnosis] = useState("");
  const [medications, setMedications] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();

    onSubmit({
      patient_id: Number(patientId),
      symptoms: symptoms.split(",").map(s => s.trim()),
      diagnosis,
      proposed_medications: medications.split(",").map(m => m.trim()),
    });
  };

  return (
    <form onSubmit={handleSubmit}>
      <input placeholder="Patient ID" onChange={e => setPatientId(e.target.value)} />

      <input placeholder="Symptoms (comma separated)" 
             onChange={e => setSymptoms(e.target.value)} />

      <input placeholder="Diagnosis" 
             onChange={e => setDiagnosis(e.target.value)} />

      <input placeholder="Proposed Medications" 
             onChange={e => setMedications(e.target.value)} />

      <button type="submit">Analyze</button>
    </form>
  );
}