import React, { useState } from 'react';
import { X } from 'lucide-react';

const TagInput = ({ label, hint, tags, onChange }) => {
  const [inputValue, setInputValue] = useState('');
  const [isFocused, setIsFocused] = useState(false);

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault();
      const newTag = inputValue.trim();
      if (newTag && !tags.includes(newTag)) {
        onChange([...tags, newTag]);
        setInputValue('');
      }
    } else if (e.key === 'Backspace' && !inputValue && tags.length > 0) {
      onChange(tags.slice(0, -1));
    }
  };

  const removeTag = (tagToRemove) => {
    onChange(tags.filter(tag => tag !== tagToRemove));
  };

  return (
    <div className="form-group">
      <label className="input-label">{label}</label>
      {hint && <span className="input-hint">{hint}</span>}
      <div
        className="tag-input-container"
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          gap: '6px',
          padding: '8px 10px',
          border: `1px solid ${isFocused ? 'var(--accent)' : 'var(--border)'}`,
          borderRadius: '8px',
          backgroundColor: 'var(--bg-node)',
          minHeight: '42px',
          transition: 'border-color 0.2s',
          cursor: 'text'
        }}
        onClick={() => document.getElementById(`tag-input-${label}`)?.focus()}
      >
        {tags.map((tag, index) => (
          <div key={index} style={{
            display: 'flex',
            alignItems: 'center',
            backgroundColor: 'var(--accent)',
            color: '#1a1b26',
            padding: '2px 8px',
            borderRadius: '6px',
            fontSize: '0.85em',
            fontWeight: 500
          }}>
            <span>{tag}</span>
            <X
              size={14}
              style={{ marginLeft: '4px', cursor: 'pointer', opacity: 0.7 }}
              onClick={(e) => { e.stopPropagation(); removeTag(tag); }}
              onMouseOver={(e) => e.currentTarget.style.opacity = 1}
              onMouseOut={(e) => e.currentTarget.style.opacity = 0.7}
            />
          </div>
        ))}
        <input
          id={`tag-input-${label}`}
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          placeholder={tags.length === 0 ? "Type and press Enter..." : ""}
          style={{
            flex: 1,
            border: 'none',
            outline: 'none',
            backgroundColor: 'transparent',
            color: 'var(--text-main)',
            minWidth: '120px',
            fontSize: '0.95em',
            fontFamily: 'inherit'
          }}
        />
      </div>
    </div>
  );
};

export default TagInput;
