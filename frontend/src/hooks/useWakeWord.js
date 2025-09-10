import { useEffect } from 'react';

export default function useWakeWord(triggerCallback) {
  useEffect(() => {
    let isCancelled = false;
    const meow = new Audio("/assets/meow.mp3");

    async function listenLoop() {
      while (!isCancelled) {
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          const mediaRecorder = new MediaRecorder(stream);
          const chunks = [];

          mediaRecorder.ondataavailable = (e) => {
            if (e.data.size > 0) chunks.push(e.data);
          };

          mediaRecorder.onstop = async () => {
            const blob = new Blob(chunks, { type: 'audio/webm' });
            const arrayBuffer = await blob.arrayBuffer();
            const base64 = btoa(String.fromCharCode(...new Uint8Array(arrayBuffer)));

            const res = await fetch(window.backendURL + "/transcribe", {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
                "Authorization": "Bearer CATCHATPRO2025"
              },
              body: JSON.stringify({ base64_audio: base64, filename: "wake_word.wav" })
            });
            const json = await res.json();
            const t = json.transcript?.toLowerCase() || "";
            if (t.includes("cat") || t.includes("hey cat") || t.includes("yo cat")) {
              meow.play();
              triggerCallback(t);
            }
          };

          mediaRecorder.start();
          setTimeout(() => mediaRecorder.stop(), 5000);
        } catch (err) {
          console.error("WakeWord mic error:", err);
        }
        await new Promise(r => setTimeout(r, 7000));
      }
    }

    listenLoop();
    return () => { isCancelled = true; };
  }, [triggerCallback]);
}