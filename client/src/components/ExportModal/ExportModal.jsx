// client/src/components/ExportModal/ExportModal.jsx
import React, { useState } from 'react';
import { toast } from 'react-toastify';
import client from '../../api/client';

function ExportModal({ show, onHide, song }) {
  const [format, setFormat] = useState('wav');
  const [loudness, setLoudness] = useState(-14);
  const [metadata, setMetadata] = useState({
    title: song?.title || '',
    artist: '',
    album: '',
    genre: '',
    year: new Date().getFullYear(),
  });

  const handleExport = async () => {
    try {
      const response = await client.post('/api/export', {
        song_id: song.id,
        format,
        loudness_target: loudness,
        metadata,
      });

      toast.success('Export successful!');
      // Trigger download
      const link = document.createElement('a');
      link.href = response.data.download_url;
      link.download = `${metadata.title}.${format}`;
      link.click();
      onHide();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Export failed');
    }
  };

  if (!show) return null;

  return (
    <div className="modal show d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
      <div className="modal-dialog modal-dialog-centered">
        <div className="modal-content">
          <div className="modal-header">
            <h5 className="modal-title">Export Song</h5>
            <button type="button" className="btn-close" onClick={onHide}></button>
          </div>
          <div className="modal-body">
            <div className="mb-3">
              <label className="form-label">Format</label>
              <select className="form-select" value={format} onChange={(e) => setFormat(e.target.value)}>
                <option value="wav">WAV 24-bit</option>
                <option value="flac">FLAC 24-bit</option>
                <option value="mp3">MP3 320kbps</option>
                <option value="stems">Stems ZIP</option>
              </select>
            </div>

            <div className="mb-3">
              <label className="form-label">Loudness Target</label>
              <select className="form-select" value={loudness} onChange={(e) => setLoudness(parseFloat(e.target.value))}>
                <option value={-14}>-14 LUFS (Spotify, YouTube)</option>
                <option value={-16}>-16 LUFS (Apple Music)</option>
              </select>
            </div>

            <div className="mb-3">
              <label className="form-label">Title</label>
              <input
                type="text"
                className="form-control"
                value={metadata.title}
                onChange={(e) => setMetadata({ ...metadata, title: e.target.value })}
              />
            </div>

            <div className="mb-3">
              <label className="form-label">Artist</label>
              <input
                type="text"
                className="form-control"
                value={metadata.artist}
                onChange={(e) => setMetadata({ ...metadata, artist: e.target.value })}
              />
            </div>

            <div className="mb-3">
              <label className="form-label">Album</label>
              <input
                type="text"
                className="form-control"
                value={metadata.album}
                onChange={(e) => setMetadata({ ...metadata, album: e.target.value })}
              />
            </div>

            <div className="mb-3">
              <label className="form-label">Genre</label>
              <input
                type="text"
                className="form-control"
                value={metadata.genre}
                onChange={(e) => setMetadata({ ...metadata, genre: e.target.value })}
              />
            </div>

            <div className="mb-3">
              <label className="form-label">Year</label>
              <input
                type="number"
                className="form-control"
                value={metadata.year}
                onChange={(e) => setMetadata({ ...metadata, year: parseInt(e.target.value) })}
              />
            </div>
          </div>
          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onHide}>
              Cancel
            </button>
            <button type="button" className="btn btn-primary" onClick={handleExport}>
              Export
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ExportModal;
