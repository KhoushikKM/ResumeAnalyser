import React, { useState } from 'react';

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!file) return alert("Please select a file first!");
    
    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/analyze', {
        method: 'POST',
        body: formData,
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error("Error analyzing resume:", error);
      alert("Failed to connect to the Python backend.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: '800px', margin: 'auto', padding: '40px', fontFamily: 'sans-serif' }}>
      <header style={{ textAlign: 'center', marginBottom: '40px' }}>
        <h1 style={{ fontSize: '2.5rem', color: '#2563eb' }}>AI Resume Scorer</h1>
        <p>Upload your PDF and get instant HR feedback</p>
      </header>

      <div style={{ border: '2px dashed #cbd5e1', padding: '30px', textAlign: 'center', borderRadius: '12px' }}>
        <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} />
        <br /><br />
        <button 
          onClick={handleUpload} 
          disabled={loading}
          style={{ backgroundColor: '#2563eb', color: 'white', padding: '10px 25px', border: 'none', borderRadius: '6px', cursor: 'pointer' }}
        >
          {loading ? "Analyzing..." : "Upload & Score"}
        </button>
      </div>

      {result && (
        <div style={{ marginTop: '40px', backgroundColor: '#f8fafc', padding: '30px', borderRadius: '12px' }}>
          <div style={{ fontSize: '3rem', fontWeight: 'bold', color: result.score > 70 ? '#16a34a' : '#dc2626' }}>
            {result.score}%
          </div>
          <p><em>{result.summary}</em></p>
          
          <h3>✅ Key Strengths</h3>
          <ul>{result.strengths.map((s, i) => <li key={i}>{s}</li>)}</ul>

          <h3>🚀 Improvements Needed</h3>
          <ul>{result.improvements.map((im, i) => <li key={i}>{im}</li>)}</ul>
        </div>
      )}
    </div>
  );
}

export default App;