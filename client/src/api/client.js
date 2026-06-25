// client/src/api/client.js
import axios from 'axios';

const client = axios.create({
  baseURL: 'http://localhost:4300',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor — attach JWT token if present
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('studio_ai_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export default client;
