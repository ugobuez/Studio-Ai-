// client/src/components/GeneratePanel/GeneratePanel.jsx
import React, { useState } from 'react';
import { toast } from 'react-toastify';
import useStore from '../../store/useStore';
import { useJobStatus } from '../../hooks/useJobStatus';
import StyleTagPicker from '../StyleTagPicker/StyleTagPicker';
import UploadSample from '../UploadSample/UploadSample';
import client from '../../api/client';

function GeneratePanel() {
  const {
    prompt,
    lyrics,
    styleTags,
    durationSeconds,
    jobId,
    setPrompt,
    setLyrics,
    setDuration,
    setJobId,
    setJobStatus,
    reset,
  } = useStore();

  const [isGenerating, setIsGenerating] = useState(false);

  // Use SSE hook to track job status
  useJobStatus(jobId);

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      toast.error('Please describe your song');
      return;
    }

    setIsGenerating(true);
    reset();

    try {
      const response = await client.post('/api/generate', {
        prompt,
        lyrics: lyrics || undefined,
        style_tags: styleTags,
        duration_seconds: durationSeconds,
      });

      const { job_id } = response.data;
      setJobId(job_id);
      setJobStatus('queued', 0);
      toast.success('Generation started!');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Generation failed');
      setIsGenerating(false);
    }
  };

  return (
    <div className="glass-card">
      <h4 className="mb-4">Generate Song</h4>

      <div className="mb-3">
        <label className="form-label">Describe your song</label>
        <textarea
          className="form-control"
          rows="3"
          placeholder="e.g., An energetic Afrobeat song about Lagos nights with danceable rhythms..."
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
        />
      </div>

      <div className="mb-3">
        <label className="form-label">Lyrics (optional)</label>
        <textarea
          className="form-control"
          rows="4"
          placeholder="[Verse 1]
City lights, city nights...

[Chorus]
..."
          value={lyrics}
          onChange={(e) => setLyrics(e.target.value)}
        />
      </div>

      <StyleTagPicker />

      <UploadSample />

      <div className="mb-3">
        <label className="form-label">Duration: {durationSeconds}s</label>
        <input
          type="range"
          className="form-range"
          min="30"
          max="300"
          step="10"
          value={durationSeconds}
          onChange={(e) => setDuration(parseInt(e.target.value))}
        />
      </div>

      <button
        className="btn btn-generate w-100"
        onClick={handleGenerate}
        disabled={isGenerating}
      >
        {isGenerating ? 'Generating...' : 'Generate Song'}
      </button>
    </div>
  );
}

export default GeneratePanel;
