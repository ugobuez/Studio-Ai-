// client/src/components/SongLibrary/SongLibrary.jsx
import React, { useEffect } from 'react';
import useStore from '../../store/useStore';
import client from '../../api/client';
import { toast } from 'react-toastify';

function SongLibrary() {
  const { songs, setSongs, setSong, addSong } = useStore();

  useEffect(() => {
    fetchSongs();
  }, []);

  const fetchSongs = async () => {
    try {
      const response = await client.get('/api/songs');
      setSongs(response.data);
    } catch (error) {
      toast.error('Failed to fetch songs');
    }
  };

  const handlePlaySong = (song) => {
    setSong(song, song.file_path_mp3);
  };

  if (songs.length === 0) {
    return (
      <div className="glass-card text-center py-5">
        <p className="text-muted">No songs yet. Generate your first song!</p>
      </div>
    );
  }

  return (
    <div className="glass-card">
      <div className="list-group">
        {songs.map((song) => (
          <div
            key={song.id}
            className="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
            onClick={() => handlePlaySong(song)}
            style={{ cursor: 'pointer' }}
          >
            <div>
              <h6 className="mb-1">{song.title}</h6>
              <p className="small text-muted mb-0">{song.prompt}</p>
              <small className="text-muted">
                {song.style_tags.join(', ')} | {song.duration_seconds}s
              </small>
            </div>
            <button className="btn btn-sm btn-outline-primary">▶</button>
          </div>
        ))}
      </div>
    </div>
  );
}

export default SongLibrary;
