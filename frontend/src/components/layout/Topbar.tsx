import {
  Bell,
  ChevronDown,
  Menu,
  Upload
} from "lucide-react";

import PageHeader from "./PageHeader";
import { setActiveDatasetId, useCurrentDataset } from "../../hooks/useDataset";
import { logout } from "../../services/auth";

export default function Topbar({ onMenu, onUpload }: { onMenu: () => void; onUpload: () => void }) {
  const datasets = useCurrentDataset();
  const storedUser = localStorage.getItem("insightforge_user");
  const user = storedUser ? JSON.parse(storedUser) as { name?: string } : null;

  return (
    <header className="topbar">

      <div className="topbar-left">
        <button
          className="mobile-menu-toggle"
          onClick={onMenu}
          aria-label="Open navigation"
        >
          <Menu size={19} />
        </button>
        <PageHeader />
      </div>

      <div className="topbar-actions">
        <button className="topbar-upload topbar-upload--primary" onClick={onUpload}>
          <Upload size={15} /> Upload dataset
        </button>

        <button
          className="icon-button"
          aria-label="Notifications"
        >
          <Bell size={17} />
        </button>

        <div className="dataset-selector">
          <div>
            <span className="dataset-selector__label">
              Dataset
            </span>
            {datasets.dataset ? (
              <select
                className="dataset-selector__value"
                aria-label="Select active dataset"
                value={datasets.dataset.id}
                onChange={event => setActiveDatasetId(event.target.value)}
              >
                {datasets.availableDatasets.map(dataset => (
                  <option key={dataset.id} value={dataset.id}>
                    {dataset.filename}
                  </option>
                ))}
              </select>
            ) : (
              <span className="dataset-selector__value">Upload a dataset</span>
            )}
          </div>
          {user && (
            <button
              className="icon-button"
              onClick={async () => {
                try {
                  await logout();
                } finally {
                  window.location.assign("/auth");
                }
              }}
              title={`Signed in as ${user.name ?? "User"} — sign out`}
              aria-label="Sign out"
            >
              {user.name?.charAt(0)?.toUpperCase() ?? "U"}
            </button>
          )}
          <ChevronDown size={14} />
        </div>
      </div>

    </header>
  );
}
