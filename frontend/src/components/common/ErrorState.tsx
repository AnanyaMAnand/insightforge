interface ErrorStateProps {
  message?: string;
  onRetry?: () => void;
}

export default function ErrorState({
  message = "The analysis could not be loaded.",
  onRetry
}: ErrorStateProps) {

  return (
    <div
      className="state-panel state-panel--error"
      role="alert"
    >
      <div>
        <strong>
          Analysis unavailable
        </strong>

        <p>
          {message}
        </p>

        {onRetry && (
          <button
            className="text-button"
            onClick={onRetry}
          >
            Try again
          </button>
        )}
      </div>
    </div>
  );
}