import React, { createContext, useState, useContext, useEffect, useRef } from 'react';

const LogContext = createContext();

export const LogProvider = ({ children }) => {
  const [logs, setLogs] = useState([]);
  const [status, setStatus] = useState("IDLE");
  const ws = useRef(null);

  const addLog = (txt) => {
    setLogs(prev => [...prev, txt]);
  };

  const clearLogs = () => setLogs([]);

  const [showTerminal, setShowTerminal] = useState(false); // Default hidden

  const toggleTerminal = () => setShowTerminal(prev => !prev);

  useEffect(() => {
    let wsInstance = null;
    let timeoutId = null;
    let isMounted = true;

    const connect = () => {
      if (!isMounted) return;

      wsInstance = new WebSocket("ws://localhost:8000/ws");
      ws.current = wsInstance;

      wsInstance.onopen = () => {
        if (!isMounted) { wsInstance.close(); return; }
        console.log("WS Connected");
        setStatus("CONNECTED");
      };

      wsInstance.onmessage = (event) => {
        if (!isMounted) return;
        addLog(event.data);
      };

      wsInstance.onclose = () => {
        if (!isMounted) return;
        console.log("WS Disconnected. Reconnecting in 3s...");
        setStatus("DISCONNECTED");
        timeoutId = setTimeout(connect, 3000);
      };

      wsInstance.onerror = (err) => {
        console.error("WS Error:", err);
        if (isMounted) wsInstance.close();
      };
    };

    connect();

    return () => {
      isMounted = false;
      if (timeoutId) clearTimeout(timeoutId);
      if (wsInstance) {
        wsInstance.onclose = null; // Prevent reconnect loop
        wsInstance.close();
      }
    };
  }, []);

  return (
    <LogContext.Provider value={{ logs, addLog, clearLogs, status, setStatus, showTerminal, toggleTerminal, setShowTerminal }}>
      {children}
    </LogContext.Provider>
  );
};

export const useLogs = () => useContext(LogContext);