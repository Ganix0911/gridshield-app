import React, { useState, useEffect, useCallback } from 'react';

/**
 * GridShield Dashboard
 * Displays substation status, telemetry data, and alerts.
 * Polls the backend API every 5 seconds.
 */

const API_BASE = process.env.REACT_APP_API_URL || '/api';

function App() {
  const [substations, setSubstations] = useState([]);
  const [telemetry, setTelemetry] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [toast, setToast] = useState(null);

  // Show a toast notification (auto-dismisses after 3s)
  const showToast = (message, type = 'success') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  };

  // Fetch data from backend
  const fetchData = useCallback(async () => {
    try {
      const [subRes, telRes] = await Promise.all([
        fetch(`${API_BASE}/substations`),
        fetch(`${API_BASE}/telemetry?limit=20`)
      ]);

      if (!subRes.ok || !telRes.ok) throw new Error('API request failed');

      const subData = await subRes.json();
      const telData = await telRes.json();

      setSubstations(subData);
      setTelemetry(telData);
      setLastUpdate(new Date().toLocaleTimeString());
      setError(null);

      // Generate alerts from current data
      const newAlerts = [];
      subData.forEach(sub => {
        if (sub.temperature > 70) {
          newAlerts.push({ type: 'danger', message: `🔥 High Temperature: ${sub.name} (${sub.temperature}°C)` });
        }
        if (sub.voltage && sub.voltage < 215) {
          newAlerts.push({ type: 'warning', message: `⚡ Low Voltage: ${sub.name} (${sub.voltage}V)` });
        }
        if (sub.status === 'offline') {
          newAlerts.push({ type: 'danger', message: `📡 Communication Failure: ${sub.name}` });
        }
        if (sub.status === 'critical') {
          newAlerts.push({ type: 'danger', message: `🚨 Critical: ${sub.name}` });
        }
      });
      setAlerts(newAlerts);
      setLoading(false);
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  }, []);

  // Poll every 5 seconds
  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, [fetchData]);

  // Simulate failure
  const simulateFailure = async () => {
    try {
      const res = await fetch(`${API_BASE}/simulate-failure`, { method: 'POST' });
      const data = await res.json();
      showToast(`🔥 ${data.message}`, 'danger');
      fetchData();
    } catch (err) {
      showToast('Failed to simulate: ' + err.message, 'error');
    }
  };

  // Simulate outage
  const simulateOutage = async () => {
    try {
      const res = await fetch(`${API_BASE}/simulate-outage`, { method: 'POST' });
      const data = await res.json();
      showToast(`📡 ${data.message}`, 'warning');
      fetchData();
    } catch (err) {
      showToast('Failed to simulate: ' + err.message, 'error');
    }
  };

  // Status badge component
  const StatusBadge = ({ status }) => {
    const colors = {
      normal: '#27ae60',
      warning: '#f39c12',
      critical: '#e74c3c',
      offline: '#95a5a6'
    };
    return (
      <span className="status-badge" style={{ backgroundColor: colors[status] || '#95a5a6' }}>
        {status || 'unknown'}
      </span>
    );
  };

  if (loading) {
    return (
      <div className="loading">
        <h2>⚡ GridShield Loading...</h2>
      </div>
    );
  }

  return (
    <div className="app">
      {/* Toast Notification */}
      {toast && (
        <div className={`toast toast-${toast.type}`}>
          {toast.message}
        </div>
      )}

      {/* Header */}
      <header className="header">
        <h1>⚡ GridShield</h1>
        <p>National Energy Grid Monitoring Platform</p>
        {lastUpdate && <span className="last-update">Last update: {lastUpdate}</span>}
      </header>

      {/* Error Banner */}
      {error && (
        <div className="alert-banner error">
          ⚠️ Connection Error: {error}. Retrying...
        </div>
      )}

      {/* Stats Row */}
      <div className="stats-row">
        <div className="stat-card">
          <h3>{substations.length}</h3>
          <p>Total Substations</p>
        </div>
        <div className="stat-card green">
          <h3>{substations.filter(s => s.status === 'normal').length}</h3>
          <p>Active</p>
        </div>
        <div className="stat-card yellow">
          <h3>{substations.filter(s => s.status === 'warning').length}</h3>
          <p>Warning</p>
        </div>
        <div className="stat-card red">
          <h3>{substations.filter(s => s.status === 'critical' || s.status === 'offline').length}</h3>
          <p>Critical / Offline</p>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="actions">
        <button className="btn btn-danger" onClick={simulateFailure}>
          🔥 Simulate Failure
        </button>
        <button className="btn btn-warning" onClick={simulateOutage}>
          📡 Simulate Outage
        </button>
      </div>

      {/* Alerts Panel */}
      {alerts.length > 0 && (
        <div className="alerts-panel">
          <h2>🚨 Active Alerts ({alerts.length})</h2>
          {alerts.map((alert, i) => (
            <div key={i} className={`alert-item ${alert.type}`}>
              {alert.message}
            </div>
          ))}
        </div>
      )}

      {/* Substations Table */}
      <div className="table-container">
        <h2>📊 Substation Status</h2>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Location</th>
              <th>Voltage (V)</th>
              <th>Current (A)</th>
              <th>Temperature (°C)</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {substations.map(sub => (
              <tr key={sub.id} className={sub.status === 'critical' ? 'row-critical' : ''}>
                <td>{sub.id}</td>
                <td>{sub.name}</td>
                <td>{sub.location}</td>
                <td>{sub.voltage ? sub.voltage.toFixed(1) : '—'}</td>
                <td>{sub.current_amp ? sub.current_amp.toFixed(1) : '—'}</td>
                <td className={sub.temperature > 70 ? 'high-temp' : ''}>
                  {sub.temperature ? sub.temperature.toFixed(1) : '—'}
                </td>
                <td><StatusBadge status={sub.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Telemetry History */}
      <div className="table-container">
        <h2>📈 Recent Telemetry</h2>
        <table>
          <thead>
            <tr>
              <th>Substation</th>
              <th>Voltage</th>
              <th>Current</th>
              <th>Temperature</th>
              <th>Status</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            {telemetry.map(tel => (
              <tr key={tel.id}>
                <td>{tel.substation_name}</td>
                <td>{tel.voltage?.toFixed(1)}</td>
                <td>{tel.current_amp?.toFixed(1)}</td>
                <td>{tel.temperature?.toFixed(1)}</td>
                <td><StatusBadge status={tel.status} /></td>
                <td>{tel.timestamp ? new Date(tel.timestamp).toLocaleString() : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Footer */}
      <footer className="footer">
        <p>GridShield v1.0 — College DevOps Project</p>
      </footer>
    </div>
  );
}

export default App;
