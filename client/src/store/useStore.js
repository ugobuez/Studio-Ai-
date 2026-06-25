// client/src/store/useStore.js
import { create } from 'zustand';

const useStore = create((set, get) => ({
  // Generation state
  prompt: '',
  lyrics: '',
  styleTags: [],
  durationSeconds: 180,
  seed: null,
  referenceAudioId: null,
  selectedModel: 'auto',

  // Job tracking
  jobId: null,
  jobStatus: 'idle',  // idle | queued | generating_lyrics | generating_audio | mastering | done | failed
  progress: 0,
  errorMessage: null,

  // Current song
  currentSong: null,
  audioUrl: null,

  // Library
  songs: [],

  // User
  user: null,
  isAuthenticated: false,

  // Actions
  setPrompt: (v) => set({ prompt: v }),
  setLyrics: (v) => set({ lyrics: v }),
  toggleTag: (tag) => {
    const tags = get().styleTags;
    const exists = tags.includes(tag);
    set({ styleTags: exists ? tags.filter(t => t !== tag) : [...tags, tag] });
  },
  setDuration: (v) => set({ durationSeconds: v }),
  setSeed: (v) => set({ seed: v }),
  setReferenceAudioId: (v) => set({ referenceAudioId: v }),
  setSelectedModel: (v) => set({ selectedModel: v }),

  setJobStatus: (status, progress, errorMessage = null) => set({ 
    jobStatus: status, 
    progress, 
    errorMessage 
  }),
  setJobId: (jobId) => set({ jobId }),
  
  setSong: (song, audioUrl) => set({ currentSong: song, audioUrl }),
  setSongs: (songs) => set({ songs }),
  addSong: (song) => set((state) => ({ songs: [song, ...state.songs] })),

  setUser: (user) => set({ user, isAuthenticated: !!user }),
  logout: () => set({ user: null, isAuthenticated: false }),

  reset: () => set({ 
    jobId: null, 
    jobStatus: 'idle', 
    progress: 0, 
    errorMessage: null,
    currentSong: null,
    audioUrl: null,
  }),
}));

export default useStore;
