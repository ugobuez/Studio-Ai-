// client/src/components/Navbar/Navbar.jsx
import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import useStore from '../../store/useStore';

function Navbar() {
  const location = useLocation();
  const { user, isAuthenticated, logout } = useStore();

  return (
    <nav className="navbar studio-navbar px-4">
      <div className="container-fluid">
        <Link className="navbar-brand" to="/">
          🎵 Studio AI
        </Link>
        
        <div className="navbar-nav ms-auto">
          <Link 
            className={`nav-link ${location.pathname === '/' ? 'active' : ''}`} 
            to="/"
          >
            Studio
          </Link>
          <Link 
            className={`nav-link ${location.pathname === '/library' ? 'active' : ''}`} 
            to="/library"
          >
            Library
          </Link>
          <Link 
            className={`nav-link ${location.pathname === '/distribution' ? 'active' : ''}`} 
            to="/distribution"
          >
            Distribution
          </Link>
          
          {isAuthenticated ? (
            <>
              <span className="nav-link text-muted">|</span>
              <span className="nav-link">{user?.username}</span>
              <button className="btn btn-sm btn-outline-primary ms-2" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <Link className="btn btn-sm btn-primary ms-2" to="/auth">
              Login
            </Link>
          )}
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
