import React from "react";
import { X } from "lucide-react";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger" | "warm";
  size?: "sm" | "md" | "lg";
}

export function Button({
  variant = "primary",
  size = "md",
  className = "",
  style,
  type = "button",
  ...props
}: ButtonProps) {
  const sizeClass =
    size === "sm"
      ? "min-h-9 px-3 text-xs rounded-lg"
      : size === "lg"
        ? "min-h-12 px-5 text-base rounded-xl"
        : "min-h-11 px-4 text-sm rounded-xl";

  let variantStyle: React.CSSProperties = {};
  if (variant === "primary") {
    variantStyle = { backgroundColor: "var(--accent-primary)", color: "#FFFFFF" };
  } else if (variant === "warm") {
    variantStyle = { backgroundColor: "var(--accent-warm)", color: "#FFFFFF" };
  } else if (variant === "secondary") {
    variantStyle = {
      backgroundColor: "var(--bg-subtle)",
      color: "var(--text-primary)",
      border: "1px solid var(--border-subtle)",
    };
  } else if (variant === "danger") {
    variantStyle = { backgroundColor: "var(--danger)", color: "#FFFFFF" };
  } else {
    variantStyle = { backgroundColor: "transparent", color: "var(--text-secondary)" };
  }

  return (
    <button
      type={type}
      className={`inline-flex items-center justify-center gap-2 font-medium cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed active:scale-[0.98] hover:brightness-95 ${sizeClass} ${className}`}
      style={{ ...variantStyle, ...style }}
      {...props}
    />
  );
}

export function Card({
  children,
  className = "",
  onClick,
  style,
}: {
  children: React.ReactNode;
  className?: string;
  onClick?: () => void;
  style?: React.CSSProperties;
}) {
  return (
    <div
      onClick={onClick}
      style={style}
      className={`surface-card rounded-2xl p-5 ${onClick ? "cursor-pointer hover:border-[var(--border-strong)]" : ""} ${className}`}
    >
      {children}
    </div>
  );
}

export function Badge({
  children,
  tone = "neutral",
  className = "",
}: {
  children: React.ReactNode;
  tone?: "neutral" | "olive" | "warm" | "danger";
  className?: string;
}) {
  const styles: Record<string, React.CSSProperties> = {
    neutral: {
      backgroundColor: "var(--bg-subtle)",
      color: "var(--text-secondary)",
      borderColor: "var(--border-subtle)",
    },
    olive: {
      backgroundColor: "var(--accent-primary-soft)",
      color: "var(--accent-primary)",
      borderColor: "transparent",
    },
    warm: {
      backgroundColor: "var(--accent-warm-soft)",
      color: "var(--accent-warm)",
      borderColor: "transparent",
    },
    danger: {
      backgroundColor: "var(--danger-soft)",
      color: "var(--danger)",
      borderColor: "transparent",
    },
  };
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium ${className}`}
      style={styles[tone]}
    >
      {children}
    </span>
  );
}

interface FieldProps {
  label: string;
  hint?: string;
  htmlFor?: string;
  children: React.ReactNode;
}

export function Field({ label, hint, htmlFor, children }: FieldProps) {
  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-baseline justify-between gap-2">
        <label
          htmlFor={htmlFor}
          className="text-xs font-semibold tracking-wide uppercase"
          style={{ color: "var(--text-secondary)" }}
        >
          {label}
        </label>
        {hint && (
          <span className="text-xs" style={{ color: "var(--text-muted)" }}>
            {hint}
          </span>
        )}
      </div>
      {children}
    </div>
  );
}

const inputBaseClass =
  "w-full min-h-11 rounded-xl px-3.5 py-2.5 text-sm border focus:outline-none focus:ring-2 focus:ring-[var(--accent-primary)]/30";

const inputBaseStyle: React.CSSProperties = {
  backgroundColor: "var(--bg-subtle)",
  borderColor: "var(--border-subtle)",
  color: "var(--text-primary)",
};

export function Input({ className = "", style, ...props }: React.InputHTMLAttributes<HTMLInputElement>) {
  return <input className={`${inputBaseClass} ${className}`} style={{ ...inputBaseStyle, ...style }} {...props} />;
}

export function Select({ className = "", style, ...props }: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return <select className={`${inputBaseClass} ${className}`} style={{ ...inputBaseStyle, ...style }} {...props} />;
}

export function Textarea({
  className = "",
  style,
  ...props
}: React.TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return (
    <textarea
      className={`w-full rounded-xl px-3.5 py-2.5 text-sm border focus:outline-none focus:ring-2 focus:ring-[var(--accent-primary)]/30 ${className}`}
      style={{ ...inputBaseStyle, ...style }}
      rows={3}
      {...props}
    />
  );
}

export function Skeleton({ className = "" }: { className?: string }) {
  return (
    <div
      className={`animate-pulse rounded-xl ${className}`}
      style={{ backgroundColor: "var(--bg-subtle)" }}
    />
  );
}

export function Modal({
  open,
  onClose,
  title,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
}) {
  if (!open) return null;
  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={title}
      className="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-0 sm:p-4"
      style={{ backgroundColor: "rgba(20, 18, 16, 0.55)" }}
      onClick={onClose}
    >
      <div
        className="animate-enter w-full sm:max-w-xl max-h-[90dvh] overflow-y-auto rounded-t-3xl sm:rounded-2xl p-6 safe-bottom border"
        style={{
          backgroundColor: "var(--bg-surface)",
          borderColor: "var(--border-subtle)",
          boxShadow: "var(--shadow-md)",
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between gap-4 pb-4 mb-4 border-b" style={{ borderColor: "var(--border-subtle)" }}>
          <h2 className="font-editorial text-xl font-semibold">{title}</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="min-h-10 min-w-10 grid place-items-center rounded-xl hover:bg-[var(--bg-subtle)]"
            style={{ color: "var(--text-secondary)" }}
          >
            <X className="w-5 h-5" />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <Card className="flex flex-col items-center text-center py-10 px-6 gap-3">
      <div
        className="w-12 h-12 rounded-2xl grid place-items-center"
        style={{ backgroundColor: "var(--bg-subtle)", color: "var(--accent-warm)" }}
      >
        {icon}
      </div>
      <h3 className="font-editorial text-xl font-semibold">{title}</h3>
      <p className="text-sm max-w-md leading-relaxed" style={{ color: "var(--text-secondary)" }}>
        {description}
      </p>
      {action && <div className="mt-2 flex flex-wrap items-center justify-center gap-2">{action}</div>}
    </Card>
  );
}
