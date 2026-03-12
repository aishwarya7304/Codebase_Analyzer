import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, FolderOpen, Terminal, Box } from 'lucide-react';
import { useLogs } from '../context/LogContext';

const Sidebar = () => {
  const { toggleTerminal } = useLogs();

  return (
    <div className="sidebar">
      <div className="sidebar-header" title="ARCHITECT v2.0">
        <Box size={24} color="var(--accent)" />
      </div>

      <nav>
        <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`} title="Projects">
          <FolderOpen size={20} />
        </NavLink>
        <NavLink to="/graph" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`} title="Visualizer">
          <LayoutDashboard size={20} />
        </NavLink>
      </nav>

      <div className="nav-footer">
        <button onClick={toggleTerminal} className="btn-console" title="Toggle Console">
          <Terminal size={18} />
        </button>
        <div className="status-dot" title="Status: Online"></div>
      </div>
    </div>
  );
};

export default Sidebar;