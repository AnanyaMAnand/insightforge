import { Activity, BarChart3, ChevronLeft, ChevronRight, Database, FileText, History, LayoutDashboard, MessageSquare, Plus, Search, Settings, ShieldAlert, Table } from "lucide-react";
import { NavLink } from "react-router-dom";

const navigation = [
  { label: "Overview", path: "/overview", icon: LayoutDashboard },
  { label: "Data Quality", path: "/data-quality", icon: Database },
  { label: "Trends & Charts", path: "/performance", icon: BarChart3 },
  { label: "Segment Analysis", path: "/root-cause", icon: Search },
  { label: "Anomalies", path: "/anomalies", icon: ShieldAlert },
  { label: "Data Explorer", path: "/explorer", icon: Table },
  { label: "Data Analyst Chat", path: "/chat", icon: MessageSquare },
  { label: "Reports & Insights", path: "/reports", icon: FileText },
  { label: "Agent History", path: "/history", icon: History },
  { label: "Settings", path: "/settings", icon: Settings }
];

export default function Sidebar({ collapsed, mobileOpen, onClose, onToggle, onUpload }: {
  collapsed: boolean;
  mobileOpen: boolean;
  onClose: () => void;
  onToggle: () => void;
  onUpload: () => void;
}) {
  const renderLinks = (items: typeof navigation) => items.map(({ label, path, icon: Icon }) => (
    <NavLink
      key={path}
      to={path}
      onClick={onClose}
      title={collapsed ? label : undefined}
      className={({ isActive }) => `sidebar-link ${isActive ? "sidebar-link--active" : ""}`}
      aria-current={window.location.pathname === path ? "page" : undefined}
    >
      <Icon size={18} />
      <span>{label}</span>
    </NavLink>
  ));

  return (
    <aside className={`sidebar ${collapsed ? "sidebar--collapsed" : ""} ${mobileOpen ? "sidebar--mobile-open" : ""}`}>
      <div className="sidebar-brand">
        <div className="brand-mark">
          <Activity size={18} strokeWidth={2.2} />
        </div>
        <div className="sidebar-brand-copy">
          <div className="brand-name">InsightForge</div>
          <div className="brand-subtitle">Business data workspace</div>
        </div>
        <button
          className="sidebar-toggle"
          onClick={onToggle}
          aria-label={collapsed ? "Expand navigation" : "Collapse navigation"}
          aria-expanded={!collapsed}
        >
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      <div className="sidebar-upload">
        <button
          className="sidebar-upload-button"
          onClick={onUpload}
          title={collapsed ? "Upload dataset" : undefined}
        >
          <Plus size={16} />
          <span>{collapsed ? "" : "Upload dataset"}</span>
        </button>
      </div>

      <nav className="sidebar-nav" aria-label="Main navigation">
        <div className="nav-section-label">Analysis & Insights</div>
        {renderLinks(navigation.slice(0, 5))}
        <div className="nav-section-label nav-section-label--spaced">Interactions & Reports</div>
        {renderLinks(navigation.slice(5))}
      </nav>

      <div className="sidebar-footer">
        <div className="system-status">
          <span className="status-dot" />
          <span>Workspace ready</span>
        </div>
      </div>
    </aside>
  );
}

