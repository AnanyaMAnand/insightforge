import {
  useLocation
} from "react-router-dom";

const titles: Record<
  string,
  {
    title: string;
    description: string;
  }
> = {
  "/overview": {
    title: "Business Overview",
    description:
      "Monitor business performance and material deviations."
  },

  "/anomalies": {
    title: "Anomaly Center",
    description:
      "Investigate statistically significant business deviations."
  },

  "/performance": {
    title: "Performance",
    description:
      "Explore metric behavior and historical trends."
  },

  "/root-cause": {
    title: "Root Cause Explorer",
    description:
      "Identify dimensions contributing to observed anomalies."
  },

  "/data-quality": {
    title: "Data Quality",
    description:
      "Review dataset integrity and automated cleaning operations."
  },

  "/reports": {
    title: "Reports",
    description:
      "Generate executive and analytical reports."
  },

  "/history": {
    title: "Analysis History",
    description:
      "Review previous analyses and recurring anomalies."
  },

  "/chat": {
    title: "Ask your data",
    description:
      "Ask evidence-based questions about your selected dataset."
  },

  "/explorer": {
    title: "Data Explorer",
    description:
      "Inspect the uploaded records behind your analysis."
  },

  "/settings": {
    title: "Settings",
    description:
      "Configure analysis and notification preferences."
  }
};

interface PageHeaderProps {
  title?: string;
  description?: string;
}

export default function PageHeader({ title, description }: PageHeaderProps) {
  const location = useLocation();

  const current =
    titles[location.pathname] ??
    titles["/overview"];

  const displayTitle = title ?? current?.title ?? "InsightForge BI";
  const displayDescription = description ?? current?.description ?? "AI Data Analyst Engine";

  return (
    <div>
      <h1 className="topbar-title">
        {displayTitle}
      </h1>

      <p className="topbar-description">
        {displayDescription}
      </p>
    </div>
  );
}