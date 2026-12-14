import React, { useEffect } from "react";
import { createPortal } from "react-dom";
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
      ? "min-h-9 px-3.5 text-xs rounded-full"
      : size === "lg"
        ? "min-h-12 px-6 text-sm rounded-full"
        : "min-h-10 px-4.5 text-sm rounded-full";

  let variantStyle: React.CSSProperties = {};
  if (variant === "primary") {
    variantStyle = {
      backgroundColor: "var(--accent-primary)",
      color: "var(--accent-primary-fg)",
      boxShadow: "0 1px 2px rgba(26, 19, 15, 0.14)",
    };
  } else if (variant === "warm") {
    variantStyle = {
      backgroundColor: "var(--accent-warm)",
      color: "#FFFFFF",
      boxShadow: "0 2px 10px -2px rgba(181, 97, 44, 0.42)",
    };
  } else if (variant === "secondary") {
    variantStyle = {
      backgroundColor: "var(--bg-surface)",
      color: "var(--text-primary)",
      border: "1px solid var(--border-strong)",
      boxShadow: "0 1px 2px rgba(26, 19, 15, 0.04)",
    };
  } else if (variant === "danger") {
    variantStyle = {
      backgroundColor: "var(--danger)",
      color: "#FFFFFF",
    };
  } else {
    variantStyle = {
      backgroundColor: "transparent",
      color: "var(--text-secondary)",
    };
  }

  return (
    <button
      type={type}
      className={`inline-flex items-center justify-center gap-2 font-medium tracking-[-0.005em] cursor-pointer disabled:opacity-45 disabled:cursor-not-allowed active:scale-[0.97] hover:opacity-90 ${sizeClass} ${className}`}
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
  const hasZeroPad = /\bp-0\b/.test(className);
  const handleKeyDown = onClick
    ? (e: React.KeyboardEvent<HTMLDivElement>) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onClick();
        }
      }
    : undefined;

  return (
    <div
      onClick={onClick}
      onKeyDown={handleKeyDown}
      role={onClick ? "button" : undefined}
      tabIndex={onClick ? 0 : undefined}
      style={style}
      className={`surface-card rounded-2xl ${hasZeroPad ? "" : "p-5 sm:p-6"} ${
        onClick
          ? "cursor-pointer hover:-translate-y-0.5 hover:border-[var(--border-strong)] hover:shadow-[var(--shadow-md)]"
          : ""
      } ${className}`}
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
      borderColor: "transparent",
    },
    olive: {
      backgroundColor: "var(--accent-sage-soft)",
      color: "var(--accent-sage)",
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
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-medium tracking-[0.01em] ${className}`}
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
          className="text-[11px] font-semibold tracking-[0.08em] uppercase"
          style={{ color: "var(--text-secondary)" }}
        >
          {label}
        </label>
        {hint && (
          <span className="text-[11px]" style={{ color: "var(--text-muted)" }}>
            {hint}
          </span>
        )}
      </div>
      {children}
    </div>
  );
}

const inputBaseClass =
  "w-full min-h-11 rounded-xl px-3.5 py-2.5 text-base sm:text-sm border focus:outline-none focus:border-[var(--accent-warm)] focus:ring-2 focus:ring-[var(--accent-warm)]/20";

const inputBaseStyle: React.CSSProperties = {
  backgroundColor: "var(--bg-surface)",
  borderColor: "var(--border-strong)",
  color: "var(--text-primary)",
  boxShadow: "inset 0 1px 2px rgba(26, 19, 15, 0.03)",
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
      className={`w-full rounded-xl px-3.5 py-2.5 text-base sm:text-sm border focus:outline-none focus:border-[var(--accent-warm)] focus:ring-2 focus:ring-[var(--accent-warm)]/20 ${className}`}
      style={{ ...inputBaseStyle, ...style }}
      rows={3}
      {...props}
    />
  );
}

export function Skeleton({ className = "" }: { className?: string }) {
  return (
    <div
      className={`animate-pulse rounded-2xl ${className}`}
      style={{ backgroundColor: "var(--bg-subtle)" }}
    />
  );
}

let activeModalLocks = 0;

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
  useEffect(() => {
    if (!open) return;
    activeModalLocks += 1;
    if (activeModalLocks === 1) {
      document.body.style.overflow = "hidden";
    }
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      activeModalLocks = Math.max(0, activeModalLocks - 1);
      if (activeModalLocks === 0) {
        document.body.style.overflow = "";
      }
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [open, onClose]);

  if (!open) return null;

  const dialog = (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={title}
      className="fixed inset-0 z-[60] flex items-end sm:items-center justify-center p-0 sm:p-4 backdrop-blur-xs"
      style={{ backgroundColor: "rgba(18, 13, 10, 0.56)" }}
      onClick={onClose}
    >
      <div
        className="animate-enter w-full sm:max-w-xl max-h-[90dvh] overflow-y-auto overscroll-contain rounded-t-3xl sm:rounded-3xl p-5 sm:p-7 safe-bottom border"
        style={{
          backgroundColor: "var(--bg-surface)",
          borderColor: "var(--border-subtle)",
          boxShadow: "var(--shadow-md)",
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <div
          className="flex items-center justify-between gap-4 pb-4 mb-5 border-b"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <h2 className="font-editorial text-2xl font-medium">{title}</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="min-h-9 min-w-9 grid place-items-center rounded-full hover:bg-[var(--bg-subtle)] cursor-pointer"
            style={{ color: "var(--text-secondary)" }}
          >
            <X className="w-4 h-4" />
          </button>
        </div>
        {children}
      </div>
    </div>
  );

  if (typeof document !== "undefined") {
    return createPortal(dialog, document.body);
  }
  return dialog;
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
    <div
      className="surface-card rounded-3xl flex flex-col items-center text-center py-12 px-6 gap-3.5"
    >
      <div
        className="w-12 h-12 rounded-full grid place-items-center"
        style={{ backgroundColor: "var(--accent-warm-soft)", color: "var(--accent-warm)" }}
      >
        {icon}
      </div>
      <h3 className="font-editorial text-2xl font-medium">{title}</h3>
      <p className="text-sm max-w-md leading-relaxed" style={{ color: "var(--text-secondary)" }}>
        {description}
      </p>
      {action && <div className="mt-2 flex flex-wrap items-center justify-center gap-2.5">{action}</div>}
    </div>
  );
}
