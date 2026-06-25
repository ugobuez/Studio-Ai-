// client/src/pages/Studio.jsx
import React from 'react';
import GeneratePanel from '../components/GeneratePanel/GeneratePanel';
import WaveformPlayer from '../components/WaveformPlayer/WaveformPlayer';
import DistributionChecklist from '../components/DistributionChecklist/DistributionChecklist';

function Studio() {
  return (
    <div className="row g-4">
      <div className="col-lg-5">
        <GeneratePanel />
      </div>
      <div className="col-lg-7">
        <WaveformPlayer />
        <DistributionChecklist />
      </div>
    </div>
  );
}

export default Studio;
