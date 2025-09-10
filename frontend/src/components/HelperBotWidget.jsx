
import React, { useState, useEffect } from "react";

export default function HelperBotWidget() {
  const [visible, setVisible] = useState(false);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [userTone, setUserTone] = useState('casual'); // casual, mild, professional
  const [emergencyMode, setEmergencyMode] = useState(false);

  // Load user tone preference
  useEffect(() => {
    const savedTone = localStorage.getItem('cat_chat_tone') || 'casual';
    setUserTone(savedTone);
  }, []);

  const getEmergencyButtonText = () => {
    switch(userTone) {
      case 'mild': return '🐱 CAT took a $';
      case 'professional': return '🚨 Emergency Restore';
      default: return '🐱💩 CAT took a SHIT';
    }
  };

  const activateEmergencyButton = async () => {
    setEmergencyMode(true);
    const backendURL = window.backendURL || "";
    
    try {
      const res = await fetch(backendURL + "/cat-took-a-shit", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": "Bearer CATCHATPRO2025"
        },
        body: JSON.stringify({ 
          message: "User activated emergency button",
          tone_preference: userTone,
          level: "critical"
        })
      });
      
      const json = await res.json();
      
      if (json.status === 'cat_emergency_activated') {
        setMessages(prev => [...prev, { 
          role: "emergency", 
          text: json.user_message,
          emergency_id: json.emergency_id,
          system_restored: json.system_restored
        }]);
      } else {
        setMessages(prev => [...prev, { 
          role: "error", 
          text: json.message || "Emergency system failed"
        }]);
      }
    } catch (e) {
      setMessages(prev => [...prev, { 
        role: "error", 
        text: "❌ Emergency button failed: " + e.message 
      }]);
    } finally {
      setEmergencyMode(false);
    }
  };

  const sendMessage = async () => {
    if (!input.trim()) return;
    const userMsg = { role: "user", text: input };
    setMessages((prev) => [...prev, userMsg]);

    const backendURL = window.backendURL || "";
    try {
      // Check for emergency keywords
      const emergencyKeywords = ['broken', 'hallucinating', 'rogue', 'fucked', 'destroyed', 'shit', 'emergency'];
      const isEmergency = emergencyKeywords.some(keyword => input.toLowerCase().includes(keyword));
      
      if (isEmergency) {
        setMessages((prev) => [...prev, { 
          role: "bot", 
          text: `🚨 **EMERGENCY DETECTED** 🚨\n\nIt sounds like something went seriously wrong!\n\nI can activate the **${getEmergencyButtonText()}** to:\n🛑 Stop all autonomous operations\n📞 Alert the development team\n🔄 Restore from last known good backup\n✅ Get your system working again\n\n**Do you want me to activate emergency restore?**`,
          showEmergencyButton: true
        }]);
        setInput("");
        return;
      }
      
      const res = await fetch(backendURL + "/helperbot/respond", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": "Bearer CATCHATPRO2025"
        },
        body: JSON.stringify({ prompt: input, tone_preference: userTone })
      });
      const json = await res.json();
      setMessages((prev) => [...prev, { 
        role: "bot", 
        text: json.reply || "⚠️ No reply",
        action_available: json.action_available,
        action_type: json.action_type,
        emergency_available: json.emergency_available
      }]);
    } catch (e) {
      setMessages((prev) => [...prev, { role: "bot", text: "❌ Error: " + e.message }]);
    } finally {
      setInput("");
    }
  };

  return (
    <div className="fixed bottom-4 right-4">
      {/* Tone Selector */}
      <div className="mb-2 text-right">
        <select 
          value={userTone} 
          onChange={(e) => {
            setUserTone(e.target.value);
            localStorage.setItem('cat_chat_tone', e.target.value);
          }}
          className="text-xs px-2 py-1 border rounded bg-white"
        >
          <option value="casual">Casual 🤬</option>
          <option value="mild">Family-Friendly 😊</option>
          <option value="professional">Professional 👔</option>
        </select>
      </div>
      
      {/* Emergency Button - Always Visible */}
      <div className="mb-2">
        <button 
          onClick={activateEmergencyButton}
          disabled={emergencyMode}
          className={`w-full p-3 text-white font-bold rounded shadow transition-all ${
            emergencyMode 
              ? 'bg-gray-500 cursor-not-allowed' 
              : userTone === 'professional'
                ? 'bg-red-600 hover:bg-red-700'
                : 'bg-red-500 hover:bg-red-600 animate-pulse'
          }`}
        >
          {emergencyMode ? '🔄 Activating...' : getEmergencyButtonText()}
        </button>
      </div>
      
      {/* Main HelperBot Button */}
      <button 
        onClick={() => setVisible(!visible)} 
        className="w-full p-2 bg-blue-500 text-white rounded shadow hover:bg-blue-600 transition-colors"
      >
        {visible ? "Close HelperBot" : "Open HelperBot"}
      </button>
      
      {visible && (
        <div className="bg-white shadow-lg p-4 mt-2 w-80 h-96 overflow-auto rounded border">
          <h2 className="font-bold mb-2 flex items-center">
            🤖 HelperBot 
            <span className="ml-2 text-xs bg-green-100 px-2 py-1 rounded">
              {userTone === 'casual' ? '🤬' : userTone === 'mild' ? '😊' : '👔'}
            </span>
          </h2>
          
          <div className="space-y-2 text-sm max-h-64 overflow-y-auto">
            {messages.map((msg, i) => (
              <div key={i} className={msg.role === "user" ? "text-right" : "text-left"}>
                <div className={`inline-block p-2 rounded max-w-xs ${
                  msg.role === "user" 
                    ? "bg-blue-100" 
                    : msg.role === "emergency"
                      ? "bg-red-100 border border-red-300"
                      : msg.role === "error"
                        ? "bg-red-50 text-red-700"
                        : "bg-gray-100"
                }`}>
                  <div className="whitespace-pre-wrap">{msg.text}</div>
                  
                  {/* Emergency Button in Chat */}
                  {msg.showEmergencyButton && (
                    <button
                      onClick={activateEmergencyButton}
                      className="mt-2 w-full bg-red-600 text-white px-3 py-2 rounded font-bold hover:bg-red-700"
                    >
                      {getEmergencyButtonText()}
                    </button>
                  )}
                  
                  {/* Emergency Status */}
                  {msg.emergency_id && (
                    <div className="mt-2 text-xs text-gray-600">
                      Emergency ID: {msg.emergency_id}
                      {msg.system_restored && <span className="text-green-600"> ✅ Restored</span>}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
          
          <div className="mt-2 flex">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Ask for help... or say 'emergency'!"
              className="flex-grow border px-2 py-1 text-sm rounded-l"
            />
            <button 
              onClick={sendMessage} 
              className="bg-green-500 text-white px-3 py-1 text-sm rounded-r hover:bg-green-600"
            >
              Send
            </button>
          </div>
          
          {/* CAT Status Indicator */}
          <div className="mt-2 text-xs text-center text-gray-500">
            🐱 CAT Status: Healthy • Emergency Ready
          </div>
        </div>
      )}
    </div>
  );
}
