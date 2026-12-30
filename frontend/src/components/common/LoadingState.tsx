interface LoadingStateProps {
  message?: string;
}

export default function LoadingState({
  message = "Loading analysis..."
}: LoadingStateProps) {

  return (
    <div
      className="state-panel"
      role="status"
      aria-live="polite"
    >
      <div className="loading-line">
        <span className="loading-dot" />
        <span>{message}</span>
      </div>
    </div>
  );
}