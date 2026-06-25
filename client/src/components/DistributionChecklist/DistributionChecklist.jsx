// client/src/components/DistributionChecklist/DistributionChecklist.jsx
import React from 'react';

function DistributionChecklist({ song }) {
  if (!song) {
    return (
      <div className="glass-card mt-4">
        <h5 className="mb-3">Distribution Standards</h5>
        <p className="text-muted">Generate a song to check distribution compliance</p>
      </div>
    );
  }

  const checks = [
    { label: 'Sample rate: 44.1 kHz', pass: song.sample_rate === 44100 },
    { label: 'Bit depth: 24-bit', pass: song.bit_depth === 24 },
    { label: 'Loudness: -16 to -14 LUFS', pass: song.loudness_lufs <= -14 && song.loudness_lufs >= -16 },
    { label: 'True peak below -1.0 dBTP', pass: song.true_peak_dbtp <= -1.0 },
    { label: 'Duration over 30 seconds', pass: song.duration_seconds > 30 },
    { label: 'Cover art set', pass: !!song.cover_art_path },
    { label: 'Title filled', pass: !!song.title },
  ];

  return (
    <div className="glass-card mt-4">
      <h5 className="mb-3">Distribution Standards</h5>
      <div className="list-group">
        {checks.map((check, index) => (
          <div key={index} className="list-group-item d-flex justify-content-between align-items-center">
            {check.label}
            <span className={check.pass ? 'check-pass' : 'check-fail'}>
              {check.pass ? '✓ Pass' : '✗ Fail'}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default DistributionChecklist;
