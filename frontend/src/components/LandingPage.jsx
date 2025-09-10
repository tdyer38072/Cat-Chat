import React, { useState, useEffect } from 'react';

export default function LandingPage({ onEnterApp, apiStatus, selectedAI, setSelectedAI }) {
  const [currentTime, setCurrentTime] = useState(new Date());
  const [isLoaded, setIsLoaded] = useState(false);

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    const loadTimer = setTimeout(() => setIsLoaded(true), 500);
    
    return () => {
      clearInterval(timer);
      clearTimeout(loadTimer);
    };
  }, []);

  const isReady = apiStatus === 'connected';

  return (
    <div className={`landing-container ${isLoaded ? 'loaded' : ''}`}>
      {/* Animated Background */}
      <div className="landing-background">
        <div className="gradient-orb orb-1"></div>
        <div className="gradient-orb orb-2"></div>
        <div className="gradient-orb orb-3"></div>
        <div className="neural-grid">
          {Array.from({ length: 20 }, (_, i) => (
            <div key={i} className="neural-node" style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDelay: `${Math.random() * 3}s`
            }}></div>
          ))}
        </div>
      </div>

      {/* Main Content */}
      <div className="landing-content">
        {/* Header */}
        <header className="landing-header">
          <div className="logo-section">
            <div className="main-logo">
              <span className="logo-icon">🐱</span>
              <div className="logo-text">
                <h1>CAT CHAT</h1>
                <span className="version">v2.0</span>
              </div>
            </div>
            <p className="tagline">Complete AI Automation Platform</p>
          </div>

          {/* Status Bar */}
          <div className={`status-bar ${apiStatus}`}>
            <div className={`status-indicator ${apiStatus}`}>
              <div className={`pulse-dot ${apiStatus}`}></div>
              <span className="status-text">
                {apiStatus === 'connected' ? '🟢 System Ready' :
                 apiStatus === 'connecting' ? '🟡 Initializing...' :
                 '🔴 Backend Offline'}
              </span>
            </div>
            <div className="time-display">
              {currentTime.toLocaleTimeString()}
            </div>
          </div>
        </header>

        {/* Feature Showcase */}
        <div className="features-showcase">
          <div className="feature-grid">
            <div className="feature-card">
              <div className="feature-icon">🧠</div>
              <h3>Multi-AI Intelligence</h3>
              <p>Claude & OpenAI with automatic routing</p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">🔥</div>
              <h3>Firelane Automation</h3>
              <p>Visual workflow builder for complex tasks</p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">🎭</div>
              <h3>AI Personalities</h3>
              <p>Multiple personas with persistent memory</p>
            </div>
            
            <div className="feature-card">
              <div className="feature-icon">🎨</div>
              <h3>60+ Themes</h3>
              <p>Customizable visual experiences</p>
            </div>
          </div>
        </div>

        {/* AI Selection */}
        <div className="ai-selection">
          <h2>Choose Your AI Assistant</h2>
          <div className="ai-options">
            <div 
              className={`ai-card ${selectedAI === 'claude' ? 'selected' : ''}`}
              onClick={() => setSelectedAI('claude')}
            >
              <div className="ai-avatar claude">🧠</div>
              <div className="ai-info">
                <h3>Claude Sonnet 4</h3>
                <p>Thoughtful analysis and creative writing</p>
                <div className="ai-stats">
                  <span className="stat">Reasoning: ★★★★★</span>
                  <span className="stat">Creativity: ★★★★☆</span>
                </div>
              </div>
              {selectedAI === 'claude' && <div className="selection-indicator">✓</div>}
            </div>

            <div 
              className={`ai-card ${selectedAI === 'openai' ? 'selected' : ''}`}
              onClick={() => setSelectedAI('openai')}
            >
              <div className="ai-avatar openai">🤖</div>
              <div className="ai-info">
                <h3>OpenAI GPT</h3>
                <p>Versatile problem-solving and coding</p>
                <div className="ai-stats">
                  <span className="stat">Speed: ★★★★★</span>
                  <span className="stat">Code: ★★★★★</span>
                </div>
              </div>
              {selectedAI === 'openai' && <div className="selection-indicator">✓</div>}
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="action-section">
          <button 
            className={`primary-button ${isReady ? 'ready' : 'disabled'}`}
            disabled={!isReady}
            onClick={onEnterApp}
          >
            <span className="button-icon">🚀</span>
            <span className="button-text">
              {isReady ? 'Enter CAT CHAT' : 'Starting Backend...'}
            </span>
            <div className="button-glow"></div>
          </button>

          {!isReady && (
            <div className="startup-help">
              <h3>🔧 Need to start the backend?</h3>
              <div className="startup-steps">
                <div className="step">
                  <span className="step-number">1</span>
                  <span>Run: <code>ULTIMATE_LAUNCHER.bat</code></span>
                </div>
                <div className="step">
                  <span className="step-number">2</span>
                  <span>Choose option 1 (Full Launch)</span>
                </div>
                <div className="step">
                  <span className="step-number">3</span>
                  <span>Wait for connection ✨</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <footer className="landing-footer">
          <div className="footer-links">
            <a href="#" className="footer-link">Documentation</a>
            <a href="#" className="footer-link">Themes</a>
            <a href="#" className="footer-link">Settings</a>
            <a href="#" className="footer-link">About</a>
          </div>
          <p className="copyright">© 2025 CAT CHAT • Enterprise-grade AI Platform</p>
        </footer>
      </div>

      <style jsx>{`
        .landing-container {
          min-height: 100vh;
          position: relative;
          overflow: hidden;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          opacity: 0;
          transition: opacity 0.8s ease-in-out;
        }

        .landing-container.loaded {
          opacity: 1;
        }

        .landing-background {
          position: absolute;
          inset: 0;
          overflow: hidden;
        }

        .gradient-orb {
          position: absolute;
          border-radius: 50%;
          filter: blur(60px);
          opacity: 0.6;
          animation: float 8s ease-in-out infinite;
        }

        .orb-1 {
          width: 300px;
          height: 300px;
          background: linear-gradient(45deg, #ff6b6b, #ff8e53);
          top: -150px;
          left: -150px;
          animation-delay: 0s;
        }

        .orb-2 {
          width: 200px;
          height: 200px;
          background: linear-gradient(45deg, #4ecdc4, #44a08d);
          bottom: -100px;
          right: -100px;
          animation-delay: 2s;
        }

        .orb-3 {
          width: 150px;
          height: 150px;
          background: linear-gradient(45deg, #f093fb, #f5576c);
          top: 50%;
          right: 10%;
          animation-delay: 4s;
        }

        .neural-grid {
          position: absolute;
          inset: 0;
        }

        .neural-node {
          position: absolute;
          width: 2px;
          height: 2px;
          background: rgba(255, 255, 255, 0.5);
          border-radius: 50%;
          animation: pulse 2s ease-in-out infinite;
        }

        .landing-content {
          position: relative;
          z-index: 10;
          min-height: 100vh;
          display: flex;
          flex-direction: column;
          align-items: center;
          padding: 2rem;
          backdrop-filter: blur(10px);
        }

        .landing-header {
          text-align: center;
          margin-bottom: 3rem;
          width: 100%;
          max-width: 600px;
        }

        .logo-section {
          margin-bottom: 2rem;
        }

        .main-logo {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 1rem;
          margin-bottom: 1rem;
        }

        .logo-icon {
          font-size: 4rem;
          text-shadow: 0 0 20px rgba(255, 255, 255, 0.5);
          animation: bounce 2s ease-in-out infinite;
        }

        .logo-text h1 {
          font-size: 3.5rem;
          font-weight: 900;
          background: linear-gradient(45deg, #fff, #f0f0f0);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
          text-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
          margin: 0;
          letter-spacing: 2px;
        }

        .version {
          background: rgba(255, 255, 255, 0.2);
          padding: 0.2rem 0.8rem;
          border-radius: 20px;
          font-size: 0.8rem;
          color: white;
          font-weight: 600;
          margin-left: 1rem;
        }

        .tagline {
          font-size: 1.2rem;
          color: rgba(255, 255, 255, 0.9);
          margin: 0;
          font-weight: 300;
        }

        .status-bar {
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: rgba(255, 255, 255, 0.15);
          backdrop-filter: blur(10px);
          border: 1px solid rgba(255, 255, 255, 0.2);
          border-radius: 50px;
          padding: 1rem 1.5rem;
          margin-top: 1rem;
        }

        .status-indicator {
          display: flex;
          align-items: center;
          gap: 0.5rem;
        }

        .pulse-dot {
          width: 10px;
          height: 10px;
          border-radius: 50%;
          animation: pulse 1.5s ease-in-out infinite;
        }

        .pulse-dot.connected {
          background: #4ade80;
        }

        .pulse-dot.connecting {
          background: #fbbf24;
        }

        .pulse-dot.offline {
          background: #ef4444;
        }

        .status-text {
          color: white;
          font-weight: 600;
        }

        .time-display {
          color: rgba(255, 255, 255, 0.8);
          font-family: 'Courier New', monospace;
          font-size: 0.9rem;
        }

        .features-showcase {
          margin: 3rem 0;
          width: 100%;
          max-width: 1000px;
        }

        .feature-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
          gap: 1.5rem;
        }

        .feature-card {
          background: rgba(255, 255, 255, 0.1);
          backdrop-filter: blur(10px);
          border: 1px solid rgba(255, 255, 255, 0.2);
          border-radius: 20px;
          padding: 1.5rem;
          text-align: center;
          color: white;
          transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .feature-card:hover {
          transform: translateY(-5px);
          box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        }

        .feature-icon {
          font-size: 2.5rem;
          margin-bottom: 1rem;
        }

        .feature-card h3 {
          font-size: 1.1rem;
          margin: 0 0 0.5rem 0;
          font-weight: 600;
        }

        .feature-card p {
          font-size: 0.9rem;
          opacity: 0.8;
          margin: 0;
        }

        .ai-selection {
          margin: 3rem 0;
          width: 100%;
          max-width: 800px;
          text-align: center;
        }

        .ai-selection h2 {
          color: white;
          font-size: 1.8rem;
          margin-bottom: 2rem;
          font-weight: 300;
        }

        .ai-options {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
          gap: 1.5rem;
        }

        .ai-card {
          background: rgba(255, 255, 255, 0.1);
          backdrop-filter: blur(10px);
          border: 2px solid rgba(255, 255, 255, 0.2);
          border-radius: 20px;
          padding: 2rem;
          cursor: pointer;
          transition: all 0.3s ease;
          position: relative;
          display: flex;
          align-items: center;
          gap: 1.5rem;
          text-align: left;
        }

        .ai-card:hover {
          transform: translateY(-5px);
          border-color: rgba(255, 255, 255, 0.4);
        }

        .ai-card.selected {
          border-color: #4ade80;
          box-shadow: 0 0 30px rgba(74, 222, 128, 0.3);
        }

        .ai-avatar {
          font-size: 3rem;
          width: 80px;
          height: 80px;
          display: flex;
          align-items: center;
          justify-content: center;
          border-radius: 50%;
          background: rgba(255, 255, 255, 0.1);
        }

        .ai-info h3 {
          color: white;
          margin: 0 0 0.5rem 0;
          font-size: 1.3rem;
        }

        .ai-info p {
          color: rgba(255, 255, 255, 0.8);
          margin: 0 0 1rem 0;
          font-size: 0.9rem;
        }

        .ai-stats {
          display: flex;
          flex-direction: column;
          gap: 0.3rem;
        }

        .stat {
          color: rgba(255, 255, 255, 0.7);
          font-size: 0.8rem;
        }

        .selection-indicator {
          position: absolute;
          top: 1rem;
          right: 1rem;
          background: #4ade80;
          color: white;
          width: 30px;
          height: 30px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: bold;
        }

        .action-section {
          margin: 3rem 0;
          text-align: center;
        }

        .primary-button {
          background: linear-gradient(45deg, #4ade80, #22c55e);
          border: none;
          border-radius: 50px;
          padding: 1.2rem 3rem;
          color: white;
          font-size: 1.1rem;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.3s ease;
          position: relative;
          overflow: hidden;
          display: flex;
          align-items: center;
          gap: 0.8rem;
          margin: 0 auto;
        }

        .primary-button.disabled {
          background: rgba(255, 255, 255, 0.2);
          color: rgba(255, 255, 255, 0.5);
          cursor: not-allowed;
        }

        .primary-button.ready:hover {
          transform: translateY(-2px);
          box-shadow: 0 10px 30px rgba(74, 222, 128, 0.4);
        }

        .button-glow {
          position: absolute;
          inset: 0;
          border-radius: 50px;
          background: linear-gradient(45deg, transparent, rgba(255, 255, 255, 0.2), transparent);
          transform: translateX(-100%);
          transition: transform 0.6s ease;
        }

        .primary-button.ready:hover .button-glow {
          transform: translateX(100%);
        }

        .startup-help {
          margin-top: 2rem;
          background: rgba(255, 255, 255, 0.1);
          backdrop-filter: blur(10px);
          border: 1px solid rgba(255, 255, 255, 0.2);
          border-radius: 20px;
          padding: 2rem;
          color: white;
          max-width: 500px;
          margin-left: auto;
          margin-right: auto;
        }

        .startup-help h3 {
          margin: 0 0 1.5rem 0;
          font-size: 1.1rem;
          font-weight: 600;
        }

        .startup-steps {
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }

        .step {
          display: flex;
          align-items: center;
          gap: 1rem;
        }

        .step-number {
          background: rgba(255, 255, 255, 0.2);
          color: white;
          width: 30px;
          height: 30px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: bold;
          font-size: 0.9rem;
        }

        .step code {
          background: rgba(0, 0, 0, 0.3);
          padding: 0.2rem 0.5rem;
          border-radius: 6px;
          font-family: 'Courier New', monospace;
          font-size: 0.8rem;
        }

        .landing-footer {
          margin-top: auto;
          text-align: center;
          color: rgba(255, 255, 255, 0.7);
          width: 100%;
        }

        .footer-links {
          display: flex;
          justify-content: center;
          gap: 2rem;
          margin-bottom: 1rem;
          flex-wrap: wrap;
        }

        .footer-link {
          color: rgba(255, 255, 255, 0.8);
          text-decoration: none;
          font-size: 0.9rem;
          transition: color 0.3s ease;
        }

        .footer-link:hover {
          color: white;
        }

        .copyright {
          font-size: 0.8rem;
          margin: 0;
        }

        @keyframes float {
          0%, 100% { transform: translateY(0) rotate(0deg); }
          50% { transform: translateY(-20px) rotate(180deg); }
        }

        @keyframes bounce {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(-10px); }
        }

        @keyframes pulse {
          0%, 100% { opacity: 0.5; transform: scale(1); }
          50% { opacity: 1; transform: scale(1.2); }
        }

        @media (max-width: 768px) {
          .landing-content {
            padding: 1rem;
          }
          
          .logo-text h1 {
            font-size: 2.5rem;
          }
          
          .ai-options {
            grid-template-columns: 1fr;
          }
          
          .ai-card {
            flex-direction: column;
            text-align: center;
          }
          
          .footer-links {
            flex-direction: column;
            gap: 1rem;
          }
        }
      `}</style>
    </div>
  );
}
