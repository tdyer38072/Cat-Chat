// === index.jsx ===
// 📁 Frontend Root Config

import React from 'react';
import { createRoot } from 'react-dom/client';
// Point to the application entry within the src folder. Without this fix
// bundlers like Vite would fail to locate the correct file, since this
// index.jsx lives at the project root while the app lives in /src.
import App from './src/App.jsx';
import './src/styles.css';

createRoot(document.getElementById('root')).render(<App />);
