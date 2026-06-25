// client/src/components/UploadSample/UploadSample.jsx
import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { toast } from 'react-toastify';
import useStore from '../../store/useStore';
import client from '../../api/client';

function UploadSample() {
  const { setReferenceAudioId } = useStore();
  const [uploadedFile, setUploadedFile] = useState(null);
  const [uploading, setUploading] = useState(false);

  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setUploading(true);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await client.post('/api/upload-sample', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const { audio_id, transcript, duration } = response.data;
      setReferenceAudioId(audio_id);
      setUploadedFile({ name: file.name, transcript, duration });
      toast.success('Sample uploaded successfully!');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Upload failed');
    } finally {
      setUploading(false);
    }
  }, [setReferenceAudioId]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'audio/*': ['.wav', '.mp3', '.flac', '.m4a'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  });

  return (
    <div className="mb-4">
      <label className="form-label">Voice Sample (optional)</label>
      <div
        {...getRootProps()}
        className={`dropzone ${isDragActive ? 'active' : ''}`}
      >
        <input {...getInputProps()} />
        {uploading ? (
          <p>Uploading...</p>
        ) : uploadedFile ? (
          <div>
            <p className="mb-1">✅ {uploadedFile.name}</p>
            {uploadedFile.transcript && (
              <p className="small text-muted">Transcript: {uploadedFile.transcript.substring(0, 50)}...</p>
            )}
          </div>
        ) : (
          <p>
            Drag & drop a voice sample here, or click to select
            <br />
            <small className="text-muted">WAV, MP3, FLAC, M4A (max 10MB)</small>
          </p>
        )}
      </div>
    </div>
  );
}

export default UploadSample;
