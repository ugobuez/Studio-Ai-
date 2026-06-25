// client/src/pages/Library.jsx
import React from 'react';
import SongLibrary from '../components/SongLibrary/SongLibrary';

function Library() {
  return (
    <div className="container">
      <h2 className="mb-4">Your Library</h2>
      <SongLibrary />
    </div>
  );
}

export default Library;
