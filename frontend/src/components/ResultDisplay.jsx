export default function ResultDisplay({ result }) {
  if (!result) return null;

  return (
    <div>
      <h2>Result</h2>
      <pre>{result.result}</pre>

    </div>
  );
}