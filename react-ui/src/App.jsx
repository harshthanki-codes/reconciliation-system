import { useEffect, useState } from "react";
import axios from "axios";
import {
BarChart,
Bar,
XAxis,
YAxis,
Tooltip,
ResponsiveContainer,
} from "recharts";
import { Search } from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

export default function App() {
const [overview, setOverview] = useState({});
const [claims, setClaims] = useState([]);
const [filtered, setFiltered] = useState([]);
const [search, setSearch] = useState("");
const [selected, setSelected] = useState(null);

useEffect(() => {
    fetchData();
}, []);

const fetchData = async () => {
    try {
    const [o, c] = await Promise.all([
        axios.get(`${API}/analytics/overview`),
        axios.get(`${API}/claims`),
    ]);

    setOverview(o.data);
    setClaims(c.data);
    setFiltered(c.data);
    } catch (err) {
    console.error(err);
    }
};

// 🔍 SEARCH
useEffect(() => {
    const f = claims.filter(
    (c) =>
        c.invoice_id.toLowerCase().includes(search.toLowerCase()) ||
        c.issue_type.toLowerCase().includes(search.toLowerCase())
    );
    setFiltered(f);
}, [search, claims]);

// 🤖 AI INSIGHT PANEL
const getInsight = async (claim) => {
    try {
    const res = await axios.post(`${API}/ai/insights`, {
        mismatches: [claim],
    });

    setSelected({
        ...claim,
        insight: res.data.insights?.[0]?.insight || "No insight",
    });
    } catch (e) {
    console.error(e);
    }
};

// 📊 CHART DATA
const chartData = Object.values(
    claims.reduce((acc, c) => {
    acc[c.issue_type] = acc[c.issue_type] || {
        name: c.issue_type,
        count: 0,
    };
    acc[c.issue_type].count++;
    return acc;
    }, {})
);

return (
    <div className="app">
    <h1 className="title">Reconciliation Control Tower</h1>

    {/* KPI */}
    <div className="kpi-grid">
        <Card title="Total Claims" value={overview.total_claims} />
        <Card title="Open Claims" value={overview.open_claims} />
        <Card title="Blocked Amount" value={overview.blocked_amount} />
        <Card title="Recovered" value={overview.recovered_amount} />
    </div>

    {/* CHART */}
    <div className="chart-box">
        <h2>Mismatch Distribution</h2>
        <ResponsiveContainer width="100%" height={300}>
        <BarChart data={chartData}>
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" />
        </BarChart>
        </ResponsiveContainer>
    </div>

    {/* SEARCH */}
    <div className="search-box">
        <Search size={18} />
        <input
        placeholder="Search invoice or type..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        />
    </div>

    {/* TABLE */}
    <div className="table-container">
        <h2>Claims Workbench</h2>

        <table>
        <thead>
            <tr>
            <th>Invoice</th>
            <th>Type</th>
            <th>Amount</th>
            <th>Status</th>
            <th>AI</th>
            </tr>
        </thead>

        <tbody>
            {filtered.map((c) => (
            <tr key={c.claim_id}>
                <td>{c.invoice_id}</td>
                <td>{c.issue_type}</td>
                <td>₹ {c.amount}</td>
                <td className={`status ${c.status}`}>{c.status}</td>
                <td>
                <button onClick={() => getInsight(c)}>
                    Analyze
                </button>
                </td>
            </tr>
            ))}
        </tbody>
        </table>
    </div>

    {/* 🤖 AI PANEL */}
    {selected && (
        <div className="ai-panel">
        <h3>AI Insight</h3>
        <p><b>Invoice:</b> {selected.invoice_id}</p>
        <p><b>Type:</b> {selected.issue_type}</p>
        <p><b>Insight:</b> {selected.insight}</p>

        <button onClick={() => setSelected(null)}>Close</button>
        </div>
    )}
    </div>
);
}

function Card({ title, value }) {
return (
    <div className="card">
    <p>{title}</p>
    <h2>{value || 0}</h2>
    </div>
);
}