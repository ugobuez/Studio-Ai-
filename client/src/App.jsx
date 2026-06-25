// client/src/App.jsx
import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar/Navbar';
import Studio from './pages/Studio';
import Library from './pages/Library';
import Distribution from './pages/Distribution';
import Auth from './pages/Auth';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <div className="container-fluid py-4">
        <Routes>
          <Route path="/"             element={<Studio />} />
          <Route path="/library"      element={<Library />} />
          <Route path="/distribution" element={<Distribution />} />
          <Route path="/auth"         element={<Auth />} />
        </Routes>
      </div>
      <ToastContainer position="bottom-right" theme="colored" />
    </BrowserRouter>
  );
}

export default App;
