import React from 'react';
import { Link, Outlet } from 'react-router-dom';

export default function AppShell() {
  return (
    <div className="app-shell" style={{maxWidth: 1180, margin: '0 auto', fontFamily: 'system-ui, sans-serif'}}>
      <nav style={{display:'flex', justifyContent:'space-between', padding:'0.75rem 0'}}>
        <div><strong>Tasks</strong></div>
        <div style={{display:'flex', gap:'1rem'}}>
          <Link to="/">Dashboard</Link>
          <Link to="/board">Board</Link>
        </div>
      </nav>
      <Outlet />
    </div>
  );
}
