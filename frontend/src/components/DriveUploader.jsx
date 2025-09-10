
import React, { useState } from "react";

export default function DriveUploader() {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleUpload() {
    if (!file) return;
    setLoading(true);
    setMessage("");

    try {
      const reader = new FileReader();
      reader.onload = async function () {
        const base64Data = btoa(reader.result);
        const payload = {
          filename: file.name,
          mime: file.type || "application/octet-stream",
          data: base64Data,
          path: "HQ_Drop"
        };
        const res = await fetch("/upload-drive", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer CATCHATPRO2025"
          },
          body: JSON.stringify(payload)
        });
        const result = await res.json();
        if (result.status) {
          setMessage("✅ File uploaded to Drive.");
        } else {
          setMessage("❌ Upload failed: " + (result.error || JSON.stringify(result)));
        }
        setLoading(false);
      };
      reader.readAsBinaryString(file);
    } catch (e) {
      setMessage("❌ Upload error: " + e.message);
      setLoading(false);
    }
  }

  return (
    <div className="p-4 bg-white rounded-xl shadow-md space-y-2">
      <h3 className="font-bold mb-2">📤 Upload to Drive</h3>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button
        onClick={handleUpload}
        className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
        disabled={loading}
      >
        {loading ? "Uploading..." : "Upload"}
      </button>
      {message && <p className="text-sm text-gray-600">{message}</p>}
    </div>
  );
}
