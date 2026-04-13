import { useState } from "react";
import PatientForm from "../components/PatientForm";
import ResultDisplay from "../components/ResultDisplay";
import { runClinicalCheck } from "../api/clinical";

export default function Home() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (data) => {
    setLoading(true);
    try {
      const res = await runClinicalCheck(data);
      setResult(res);
    } catch (err) {
      alert(err.message);
    }
    setLoading(false);
  };

  return (
    <div>
      <h1>Clinical Decision Support</h1>

      <PatientForm onSubmit={handleSubmit} />

      {loading && <p>Loading...</p>}

      <ResultDisplay result={result} />
    </div>
  );
}