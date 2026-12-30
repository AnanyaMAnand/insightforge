import type {
  ReactNode
} from "react";

interface BadgeProps {
  children: ReactNode;
  tone?:
    | "neutral"
    | "positive"
    | "negative"
    | "warning"
    | "info";
}

export default function Badge({
  children,
  tone = "neutral"
}: BadgeProps) {

  return (
    <span
      className={[
        "if-badge",
        `if-badge--${tone}`
      ].join(" ")}
    >
      {children}
    </span>
  );
}