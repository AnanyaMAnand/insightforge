import type {
  ButtonHTMLAttributes,
  ReactNode
} from "react";

interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
  variant?:
    | "primary"
    | "secondary"
    | "ghost"
    | "danger";
  size?: "sm" | "md";
}

export default function Button({
  children,
  variant = "secondary",
  size = "md",
  className = "",
  ...props
}: ButtonProps) {

  const classes = [
    "if-button",
    `if-button--${variant}`,
    `if-button--${size}`,
    className
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button
      className={classes}
      {...props}
    >
      {children}
    </button>
  );
}