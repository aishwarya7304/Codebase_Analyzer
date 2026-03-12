import React, { useEffect, useRef } from 'react';
import { useLogs } from '../context/LogContext';
import { Terminal, Trash2, ChevronDown } from 'lucide-react';

const TerminalPanel = () => {
    const { logs, showTerminal, toggleTerminal, clearLogs } = useLogs();
    const bottomRef = useRef(null);

    useEffect(() => {
        if (showTerminal && bottomRef.current) bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }, [logs, showTerminal]);

    if (!showTerminal) return null;

    return (
        <div className="terminal-panel">
            <div className="terminal-header">
                <div className="term-title"><Terminal size={16} /> SYSTEM CONSOLE</div>
                <div className="term-actions">
                    <button onClick={clearLogs} className="btn-icon" title="Clear"><Trash2 size={16} /></button>
                    <button onClick={toggleTerminal} className="btn-icon" title="Minimize"><ChevronDown size={18} /></button>
                </div>
            </div>
            <div className="terminal-body">
                {!logs.length && <div style={{ color: 'var(--text-sub)', fontStyle: 'italic' }}>Waiting for system events...</div>}
                {logs.map((log, i) => (
                    <div key={i} style={{ marginBottom: 4, lineHeight: '1.4', wordBreak: 'break-all', fontFamily: 'monospace', display: 'flex' }}>
                        <span style={{ color: 'var(--text-sub)', marginRight: 8, flexShrink: 0 }}>{">"}</span>
                        <span style={{ color: log.includes('AGENT') ? 'var(--accent)' : 'var(--text-main)' }}>{log}</span>
                    </div>
                ))}
                <div ref={bottomRef} />
            </div>
        </div>
    );
};

export default TerminalPanel;
