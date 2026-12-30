export default function LoadingSkeleton({ className = '' }: { className?: string }){
  return (
    <div className={`animate-pulse bg-slate-100 rounded ${className}`}>
      <div className="h-4 bg-slate-200 rounded w-3/4 mb-2"></div>
      <div className="h-3 bg-slate-200 rounded w-1/2"></div>
    </div>
  );
}
