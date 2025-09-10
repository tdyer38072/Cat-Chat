// === transcribe.js ===
// 📁 Location: /api/
// 🔍 Purpose: Forwards audio blob from frontend to backend /control route for transcription.
//             Adds 'x-action: transcribe' to allow backend routing flexibility.
// =============================================================


// /api/transcribe.js — Forwards audio to your backend /control/transcribe endpoint
// Set BACKEND_URL as an env variable or replace inline below.

export const config = {
  api: { bodyParser: false },
};

export default async function handler(req, res) {
  if (req.method !== "POST") {
    res.status(405).json({ error: "Method not allowed" });
    return;
  }

  const BACKEND_URL = process.env.BACKEND_URL || "https://your-backend-url.com";

  try {
    // Capture raw audio buffer
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const buffer = Buffer.concat(chunks);

    // Forward it to your backend /control/transcribe
    const forward = await fetch(`${BACKEND_URL}/control`, {
      method: "POST",
      headers: {
        "Content-Type": "application/octet-stream",
        "x-action": "transcribe" // optional action header if your backend needs routing
      },
      body: buffer,
    });

    if (!forward.ok) {
      const err = await forward.text();
      console.error("Backend transcribe failed:", forward.status, err);
      return res.status(forward.status).json({ error: "Transcribe proxy error", details: err });
    }

    const json = await forward.json();
    return res.status(200).json({ text: json.text || "" });
  } catch (e) {
    console.error("Forwarding failed:", e);
    return res.status(500).json({ error: "Forwarding error" });
  }
}

