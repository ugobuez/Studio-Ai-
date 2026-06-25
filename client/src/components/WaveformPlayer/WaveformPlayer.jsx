// client/src/components/WaveformPlayer/WaveformPlayer.jsx
import React, { useEffect, useRef, useState } from 'react';
import WaveSurfer from 'wavesurfer.js';
import useStore from '../../store/useStore';
import ExportModal from '../ExportModal/ExportModal';

function WaveformPlayer() {
  const { currentSong, audioUrl, jobStatus, progress } = useStore();
  const waveformRef = useRef(null);
  const wavesurferRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [showExport, setShowExport] = useState(false);

  useEffect(() => {
    if (audioUrl && waveformRef.current) {
      // Destroy previous instance
      if (wavesurferRef.current) {
        wavesurferRef.current.destroy();
      }

      // Create new WaveSurfer instance
      wavesurferRef.current = WaveSurfer.create({
        container: waveformRef.current,
        waveColor: '#667eea',
        progressColor: '#f093fb',
        cursorColor: '#4facfe',
        barWidth: 2,
        barRadius: 3,
        cursorWidth: 1,
        height: 80,
        barGap: 3,
      });

      wavesurferRef.current.load(audioUrl);

      wavesurferRef.current.on('play', () => setIsPlaying(true));
      wavesurferRef.current.on('pause', () => setIsPlaying(false));
      wavesurferRef.current.on('finish', () => setIsPlaying(false));
    }

    return () => {
      if (wavesurferRef.current) {
        wavesurferRef.current.destroy();
      }
    };
  }, [audioUrl]);

  const handlePlayPause = () => {
    if (wavesurferRef.current) {
      wavesurferRef.current.playPause();
    }
  };

  const handleStop = () => {
    if (wavesurferRef.current) {
      wavesurferRef.current.stop();
      setIsPlaying(false);
    }
  };

  if (!currentSong && jobStatus === 'idle') {
    return (
      <div className="glass-card text-center py-5">
        <p className="text-muted">Generate a song to see the waveform player</p>
      </div>
    );
  }

  if (jobStatus !== 'idle' && jobStatus !== 'done') {
    return (
      <div className="glass-card">
        <h5 className="mb-3">Generating Song...</h5>
        <div className="mb-3">
          <strong>Status:</strong> {jobStatus.replace(/_/g, ' ')}
        </div>
        <div className="progress mb-3" style={{ height: '10px' }}>
          <div
            className="progress-bar progress-bar-studio"
            style={{ width: `${progress}%` }}
          />
        </div>
        <div className="text-center">
          <span className="badge bg-primary">{progress}%</span>
        </div>
      </div>
    );
  }

  return (
    <div className="glass-card">
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h5>{currentSong?.title || 'Generated Song'}</h5>
        <div className="text-muted small">
          {currentSong?.duration_seconds}s | {currentSong?.model_used}
        </div>
      </div>

      <div className="waveform-container mb-3">
        <div ref={waveformRef} />
      </div>

      <div className="d-flex gap-2 mb-3">
        <button className="btn btn-primary" onClick={handlePlayPause}>
          {isPlaying ? '⏸ Pause' : '▶ Play'}
        </button>
        <button className="btn btn-secondary" onClick={handleStop}>
          ⏹ Stop
        </button>
        <button
          className="btn btn-outline-success ms-auto"
          onClick={() => setShowExport(true)}
        >
          Export
        </button>
      </div>

      {currentSong && (
        <div className="row text-muted small">
          <div className="col-4">LUFS: {currentSong.loudness_lufs}</div>
          <div className="col-4">Peak: {currentSong.true_peak_dbtp} dBTP</div>
          <div className="col-4">{currentSong.sample_rate / 1000}kHz / {currentSong.bit_depth}-bit</div>
        </div>
      )}

      <ExportModal show={showExport} onHide={() => setShowExport(false)} song={currentSong} />
    </div>
  );
}

export default WaveformPlayer;
