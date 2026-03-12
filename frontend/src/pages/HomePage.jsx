import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Play, Loader, OctagonX, FolderGit2, Cpu } from 'lucide-react';
import { runScan, triggerAnalysis, stopProcess, getSettings, updateSettings } from '../api';
import TagInput from '../components/TagInput';
import { useLogs } from '../context/LogContext';

const Input = ({ label, hint, ...props }) => (
  <div className="form-group">
    <label className="input-label">{label}</label>
    {hint && <span className="input-hint">{hint}</span>}
    {props.type === 'select' ? (
      <select className="input-field" {...props}>{props.children}</select>
    ) : (
      <input className="input-field" {...props} onKeyDown={props.onKeyDown} />
    )}
  </div>
);

const HomePage = () => {
  const navigate = useNavigate();
  const { status, setStatus, setShowTerminal } = useLogs();
  const [config, setConfig] = useState(null);
  const [configStatus, setConfigStatus] = useState("idle");

  useEffect(() => {
    getSettings().then(setConfig);
  }, []);

  const handleSave = useCallback(async (newConfig) => {
    setConfig(newConfig);
    setConfigStatus("saving");
    try {
      await updateSettings(newConfig);
      setConfigStatus("saved");
      setTimeout(() => setConfigStatus("idle"), 2000);
    } catch {
      setConfigStatus("error");
    }
  }, []);

  const handleChange = (key, val) => handleSave({ ...config, [key]: val });


  const handleStart = async () => {
    try {
      setStatus("SCANNING");
      setShowTerminal(true);
      await runScan();
      triggerAnalysis();
      setTimeout(() => { setStatus("IDLE"); navigate('/graph'); }, 1500);
    } catch (e) {
      setStatus("ERROR");
      console.error(e);
    }
  };

  const handleStop = async () => {
    await stopProcess();
    setStatus("IDLE");
  };

  return (
    <div className="home-container">
      <div className="home-content-wrapper">
        <div className="home-header">
          <h1 className="home-title">ARCHITECT</h1>
          <p className="home-subtitle">Semantic Codebase Visualization Engine</p>
        </div>

        <div className="controls-area">
          <button className="btn-ctrl start" onClick={handleStart} disabled={status === "SCANNING"}>
            {status === "SCANNING" ? <Loader className="spin" size={20} /> : <Play fill="black" size={20} />}
            {status === "SCANNING" ? "Scanning..." : "Initialize Graph"}
          </button>

          <button className="btn-ctrl stop" onClick={handleStop} style={{ display: status === "SCANNING" ? 'flex' : 'none' }}>
            <OctagonX size={20} /> Stop
          </button>
        </div>

        {config ? (
          <div className="config-panel">
            <div className="config-header-row">
              <h2 className="config-title">Configuration</h2>
              <div className={`status-badge ${configStatus}`}>
                {configStatus === 'saving' ? "Saving..." : configStatus === 'saved' ? "Saved" : null}
              </div>
            </div>

            <div className="config-section">
              <div className="section-label">
                <FolderGit2 size={18} /> Project Environment
              </div>

              <div className="form-group" style={{ marginBottom: 20 }}>
                <Input
                  label="Root Directory"
                  value={config.current_project_path}
                  onChange={e => handleChange('current_project_path', e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleStart()}
                />
              </div>

              <div className="form-grid">
                <TagInput label="Extensions" hint="Press Enter to add" tags={config.allowed_extensions} onChange={tags => handleChange('allowed_extensions', tags)} />
                <TagInput label="Ignored Folders" hint="Press Enter to add" tags={config.blacklist_dirs} onChange={tags => handleChange('blacklist_dirs', tags)} />
                <Input label="Parallel Processes" type="number" value={config.max_parallel} onChange={e => handleChange('max_parallel', parseInt(e.target.value))} />
              </div>
            </div>

            <div className="config-section">
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 20 }}>
                <div className="section-label" style={{ marginBottom: 0 }}>
                  <Cpu size={18} /> AI Intelligence
                </div>
                <label className={`toggle-switch ${config.use_llm ? 'active' : ''}`}>
                  <input type="checkbox" checked={config.use_llm} onChange={e => handleChange('use_llm', e.target.checked)} />
                  {config.use_llm ? "ENABLED" : "DISABLED"}
                </label>
              </div>

              {config.use_llm && (
                <div className="form-grid">
                  <Input label="Provider" type="select" value={config.llm_mode} onChange={e => handleChange('llm_mode', e.target.value)}>
                    <option value="local">Local (Ollama)</option>
                    <option value="cloud">Cloud (Google/OpenAI)</option>
                  </Input>
                  <Input label="Mode" type="select" value={config.analysis_strategy} onChange={e => handleChange('analysis_strategy', e.target.value)}>
                    <option value="smart">Smart (Manual)</option>
                    <option value="complete">Complete (Auto)</option>
                  </Input>
                  {config.llm_mode === 'local' ? (
                    <>
                      <Input label="Ollama URL" value={config.ollama_url} onChange={e => handleChange('ollama_url', e.target.value)} />
                      <Input label="Model" value={config.ollama_model} onChange={e => handleChange('ollama_model', e.target.value)} />
                    </>
                  ) : (
                    <>
                      <Input label="Model" value={config.cloud_model} onChange={e => handleChange('cloud_model', e.target.value)} />
                      <Input label="API Key" type="password" value={config.cloud_api_key} onChange={e => handleChange('cloud_api_key', e.target.value)} />
                    </>
                  )}
                </div>
              )}
            </div>
          </div>
        ) : <div style={{ textAlign: 'center', color: '#888' }}>Loading configuration...</div>}
      </div>
    </div>
  );
};

export default HomePage;