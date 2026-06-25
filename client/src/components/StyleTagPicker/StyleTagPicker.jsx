// client/src/components/StyleTagPicker/StyleTagPicker.jsx
import React from 'react';
import useStore from '../../store/useStore';

function StyleTagPicker() {
  const { styleTags, toggleTag } = useStore();

  const tagGroups = {
    Genre: ['Afrobeat', 'Amapiano', 'Hip-Hop', 'R&B', 'Pop', 'EDM', 'Dancehall', 'Afropop', 'Jazz', 'Lo-Fi', 'Classical', 'Rock', 'Gospel'],
    BPM: ['70', '80', '90', '100', '110', '120', '128', '140', '160'],
    Mood: ['Energetic', 'Melancholic', 'Romantic', 'Hype', 'Chill', 'Dark', 'Uplifting', 'Aggressive'],
    Vocals: ['Male', 'Female', 'Duet', 'No Vocals', 'Falsetto', 'Rap', 'Auto-Tune'],
    Instruments: ['Guitar', 'Piano', 'Drums', 'Bass', 'Strings', 'Synth', 'Trumpet', 'Oud'],
  };

  return (
    <div className="mb-4">
      {Object.entries(tagGroups).map(([group, tags]) => (
        <div key={group} className="mb-3">
          <label className="form-label small text-muted text-uppercase">{group}</label>
          <div>
            {tags.map((tag) => (
              <span
                key={tag}
                className={`style-tag ${styleTags.includes(tag) ? 'active' : ''}`}
                onClick={() => toggleTag(tag)}
              >
                {tag}
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

export default StyleTagPicker;
