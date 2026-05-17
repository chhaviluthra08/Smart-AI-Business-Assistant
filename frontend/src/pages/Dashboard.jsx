import React, { useState, useEffect } from 'react';
import { Users, UserPlus, Flame, Activity, List, MessageSquare, Files } from 'lucide-react';
import './Dashboard.css';

export default function Dashboard() {
  const [metrics, setMetrics] = useState({ total_users: 0, total_leads: 0, hot_leads: 0 });
  const [leads, setLeads] = useState([]);
  const [workflows, setWorkflows] = useState([]);
  const [conversations, setConversations] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('leads');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('token');
        const headers = { 'Authorization': `Bearer ${token}` };
        
        const [metricsRes, leadsRes, workflowsRes, convsRes, docsRes] = await Promise.all([
          fetch('http://localhost:8000/api/admin/metrics', { headers }),
          fetch('http://localhost:8000/api/admin/leads', { headers }),
          fetch('http://localhost:8000/api/admin/workflows', { headers }),
          fetch('http://localhost:8000/api/admin/conversations', { headers }),
          fetch('http://localhost:8000/api/admin/documents', { headers })
        ]);

        if (metricsRes.ok) setMetrics(await metricsRes.json());
        if (leadsRes.ok) setLeads(await leadsRes.json());
        if (workflowsRes.ok) setWorkflows(await workflowsRes.json());
        if (convsRes.ok) setConversations(await convsRes.json());
        if (docsRes.ok) setDocuments(await docsRes.json());
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) return <div className="loading">Loading dashboard...</div>;

  return (
    <div className="dashboard-container fade-in">
      <div className="dashboard-header">
        <h2>Admin Dashboard</h2>
        <p className="subtitle">System overview and analytics.</p>
      </div>

      <div className="metrics-grid">
        <div className="metric-card glass-card">
          <div className="metric-icon"><Users size={24} /></div>
          <div className="metric-info">
            <h3>Total Users</h3>
            <p className="metric-value">{metrics.total_users}</p>
          </div>
        </div>
        <div className="metric-card glass-card">
          <div className="metric-icon"><UserPlus size={24} /></div>
          <div className="metric-info">
            <h3>Total Leads Captured</h3>
            <p className="metric-value">{metrics.total_leads}</p>
          </div>
        </div>
        <div className="metric-card glass-card">
          <div className="metric-icon hot"><Flame size={24} /></div>
          <div className="metric-info">
            <h3>Hot Leads</h3>
            <p className="metric-value">{metrics.hot_leads}</p>
          </div>
        </div>
      </div>

      <div className="dashboard-tabs">
        <button className={`tab-btn ${activeTab === 'leads' ? 'active' : ''}`} onClick={() => setActiveTab('leads')}>
          <Activity size={18} /> Leads
        </button>
        <button className={`tab-btn ${activeTab === 'workflows' ? 'active' : ''}`} onClick={() => setActiveTab('workflows')}>
          <List size={18} /> Workflow Logs
        </button>
        <button className={`tab-btn ${activeTab === 'conversations' ? 'active' : ''}`} onClick={() => setActiveTab('conversations')}>
          <MessageSquare size={18} /> Conversations
        </button>
        <button className={`tab-btn ${activeTab === 'documents' ? 'active' : ''}`} onClick={() => setActiveTab('documents')}>
          <Files size={18} /> Documents
        </button>
      </div>

      <div className="tab-content glass-card">
        {activeTab === 'leads' && (
          <div className="table-responsive">
            <table className="data-table">
              <thead><tr><th>Name</th><th>Email</th><th>Classification</th><th>Date</th></tr></thead>
              <tbody>
                {leads.length === 0 ? <tr><td colSpan="4" className="text-center">No leads yet.</td></tr> : leads.map(l => (
                  <tr key={l.id}>
                    <td>{l.name}</td><td>{l.email}</td>
                    <td><span className={`badge ${l.classification}`}>{l.classification}</span></td>
                    <td>{new Date(l.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        
        {activeTab === 'workflows' && (
          <div className="table-responsive">
            <table className="data-table">
              <thead><tr><th>Type</th><th>Status</th><th>Details</th><th>Date</th></tr></thead>
              <tbody>
                {workflows.length === 0 ? <tr><td colSpan="4" className="text-center">No workflows executed.</td></tr> : workflows.map(w => (
                  <tr key={w.id}>
                    <td>{w.workflow_type}</td>
                    <td><span className={`badge ${w.status === 'success' ? 'warm' : 'hot'}`}>{w.status}</span></td>
                    <td>{w.details}</td>
                    <td>{new Date(w.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {activeTab === 'conversations' && (
          <div className="table-responsive">
            <table className="data-table">
              <thead><tr><th>ID</th><th>User</th><th>Title</th><th>Last Updated</th></tr></thead>
              <tbody>
                {conversations.length === 0 ? <tr><td colSpan="4" className="text-center">No conversations.</td></tr> : conversations.map(c => (
                  <tr key={c.id}>
                    <td>#{c.id}</td><td>{c.user}</td><td>{c.title}</td>
                    <td>{new Date(c.updated_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {activeTab === 'documents' && (
          <div className="table-responsive">
            <table className="data-table">
              <thead><tr><th>ID</th><th>Filename</th><th>User</th><th>Status</th><th>Date</th></tr></thead>
              <tbody>
                {documents.length === 0 ? <tr><td colSpan="5" className="text-center">No documents.</td></tr> : documents.map(d => (
                  <tr key={d.id}>
                    <td>#{d.id}</td><td>{d.filename}</td><td>{d.user}</td>
                    <td><span className={`badge cold`}>{d.status}</span></td>
                    <td>{new Date(d.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
