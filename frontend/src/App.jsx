import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import HomePage from './pages/HomePage';
import VisualizerPage from './pages/VisualizerPage';
import TerminalPanel from './components/TerminalPanel';
import { LogProvider } from './context/LogContext'; // Import the provider

function App() {
  return (
    <LogProvider>
      <Router>
        <div style={{ display: 'flex', width: '100vw', height: '100vh', background: 'var(--bg-dark)' }}>
          <Sidebar />
          <div style={{ flex: 1, overflow: 'hidden', position: 'relative' }}>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/graph" element={<VisualizerPage />} />
            </Routes>
          </div>
        </div>
        <TerminalPanel />
      </Router>
    </LogProvider>
  );
}

export default App;