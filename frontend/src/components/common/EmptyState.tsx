interface EmptyStateProps {
  title: string;
  description: string;
}

export default function EmptyState({
  title,
  description
}: EmptyStateProps) {

  return (
    <div className="state-panel">
      <div>
        <strong>
          {title}
        </strong>

        <p>
          {description}
        </p>
      </div>
    </div>
  );
}