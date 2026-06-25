// client/src/pages/Distribution.jsx
import React from 'react';
import { useState } from 'react';
import useStore from '../store/useStore';
import DistributionChecklist from '../components/DistributionChecklist/DistributionChecklist';

function Distribution() {
  const { currentSong } = useStore();
  const [selectedSong, setSelectedSong] = useState(currentSong);

  return (
    <div className="container">
      <h2 className="mb-4">Distribution & Export</h2>
      
      {!selectedSong ? (
        <div className="glass-card text-center py-5">
          <p className="text-muted">Select a song from the Library or generate a new one.</p>
        </div>
      ) : (
        <div className="glass-card">
          <h4 className="mb-3">{selectedSong.title}</h4>
          <p className="text-muted mb-4">{selectedSong.prompt}</p>
          
          <div className="row">
            <div className="col-md-6">
              <h5>Export Options</h5>
              <div className="list-group">
                <button className="list-group-item list-group-item-action">
                  WAV 24-bit / 44.1kHz
                </button>
                <button className="list-group-item list-group-item-action">
                  FLAC 24-bit / 44.1kHz
                </button>
                <button className="list-group-item list-group-item-action">
                  MP3 320kbps
                </button>
                <button className="list-group-item list-group-item-action">
                  Stems ZIP
                </button>
              </div>
            </div>
            
            <div className="col-md-6">
              <h5>Distribution Standards</h5>
              <DistributionChecklist song={selectedSong} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Distribution;
