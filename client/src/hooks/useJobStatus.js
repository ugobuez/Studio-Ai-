// client/src/hooks/useJobStatus.js
import { useEffect } from 'react';
import useStore from '../store/useStore';

export function useJobStatus(jobId) {
  const setJobStatus = useStore(s => s.setJobStatus);
  const setSong = useStore(s => s.setSong);
  const setJobId = useStore(s => s.setJobId);

  useEffect(() => {
    if (!jobId) return;

    // Connect to SSE stream
    const es = new EventSource(`http://localhost:4300/api/jobs/${jobId}/stream`);

    es.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setJobStatus(data.status, data.progress);

      if (data.status === 'done') {
        // Fetch full song data from MongoDB via /api/songs/{song_id}
        if (data.song_id) {
          fetch(`http://localhost:4300/api/songs/${data.song_id}`)
            .then(res => res.json())
            .then(song => {
              setSong(song, data.audio_url);
            })
            .catch(err => console.error('Failed to fetch song:', err));
        }
        es.close();
      }
      if (data.status === 'failed') {
        es.close();
      }
    };

    es.onerror = () => es.close();
    return () => es.close();
  }, [jobId, setJobStatus, setSong, setJobId]);
}
