import { useEffect, useState, type ReactNode } from "react";
import Sidebar from "./Sidebar";
import Topbar from "./Topbar";
import DatasetUpload from "../common/DatasetUpload";

export default function AppShell({ children }: { children?: ReactNode }) {
  const [collapsed, setCollapsed] = useState(false);
  const [uploadOpen, setUploadOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  useEffect(() => {
    const openUpload = () => setUploadOpen(true);
    window.addEventListener("insightforge:open-upload", openUpload);
    return () => window.removeEventListener("insightforge:open-upload", openUpload);
  }, []);

  return (
    <div className={`app-shell ${collapsed ? "app-shell--collapsed" : ""}`}>
      <Sidebar
        collapsed={collapsed}
        mobileOpen={mobileMenuOpen}
        onClose={() => setMobileMenuOpen(false)}
        onToggle={() => setCollapsed(value => !value)}
        onUpload={() => {
          setMobileMenuOpen(false);
          setUploadOpen(true);
        }}
      />
      {mobileMenuOpen && (
        <button
          className="mobile-nav-backdrop"
          aria-label="Close navigation"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}
      <main className="app-main">
        <Topbar
          onMenu={() => setMobileMenuOpen(true)}
          onUpload={() => setUploadOpen(true)}
        />
        <div className="app-content">{children}</div>
      </main>
      <DatasetUpload open={uploadOpen} onClose={() => setUploadOpen(false)} />
    </div>
  );
}
