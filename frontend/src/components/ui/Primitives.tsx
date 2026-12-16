import { useI18n } from "@/i18n";
import React, { useEffect, useId, useRef } from "react";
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
  const generated = useId();
  let controlId: string | undefined;
  function associate(nodes: React.ReactNode): React.ReactNode {
    return React.Children.map(nodes, (child) => {
      if (controlId || !React.isValidElement<{ id?: string; children?: React.ReactNode }>(child)) return child;
      if ([Input, Select, Textarea, "input", "select", "textarea"].some(type => child.type === type)) {
        controlId = child.props.id || htmlFor || generated;
        return React.cloneElement(child, { id: controlId });
      }
      if (child.props.children && (typeof child.type === "string" || child.type === React.Fragment)) {
        return React.cloneElement(child, {}, associate(child.props.children));
      }
      return child;
    });
  }
  const controls = associate(children);
  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-baseline justify-between gap-2">
        <label
          htmlFor={controlId ?? htmlFor}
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
      {controls}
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

const dialogs: HTMLElement[] = [];
let previousOverflow = "";

export function useDialogFocus(open: boolean, onClose: () => void) {
  const ref = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {
    const dialog = ref.current;
    if (!open || !dialog) return;
    const previous = document.activeElement;
    if (!dialogs.length) {
      previousOverflow = document.body.style.overflow;
      document.body.style.overflow = "hidden";
    }
    dialogs.push(dialog);
    const controls = () => Array.from(dialog.querySelectorAll<HTMLElement>(
      "button:enabled, a[href], input:enabled:not([type=hidden]), select:enabled, textarea:enabled, [tabindex]"
    )).filter(el => el.tabIndex >= 0 && !el.closest("[hidden],[inert]") && getComputedStyle(el).display !== "none");
    if (!dialog.contains(previous)) (controls()[0] ?? dialog).focus();
    const onKeyDown = (event: KeyboardEvent) => {
      if (dialogs[dialogs.length - 1] !== dialog || event.defaultPrevented) return;
      if (event.key === "Escape") {
        event.preventDefault();
        close.current();
      } else if (event.key === "Tab") {
        const items = controls();
        const first = items[0] ?? dialog;
        const last = items[items.length - 1] ?? dialog;
        if (!dialog.contains(document.activeElement) ||
            document.activeElement === (event.shiftKey ? first : last)) {
          event.preventDefault();
          (event.shiftKey ? last : first).focus();
        }
      }
    };
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("keydown", onKeyDown);
      dialogs.splice(dialogs.indexOf(dialog), 1);
      if (!dialogs.length) document.body.style.overflow = previousOverflow;
      if (previous instanceof HTMLElement && previous.isConnected) previous.focus();
    };
  }, [open]);
  return ref;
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
  const dialogRef = useDialogFocus(open, onClose);
  const { t } = useI18n();
  if (!open) return null;

  const dialog = (
    <div
      ref={dialogRef}
      tabIndex={-1}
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
            aria-label={t("app.close")}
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

export interface Confirmation {
  message: string;
  action?: string;
  confirm: () => void;
}

export function ConfirmModal({ request, onClose }: { request: Confirmation | null; onClose: () => void }) {
  const { t } = useI18n();
  return (
    <Modal open={!!request} title={request?.action || t("app.confirmDelete")} onClose={onClose}>
      <p className="text-sm break-words">{request?.message}</p>
      <div className="mt-5 flex flex-wrap justify-end gap-2">
        <Button variant="secondary" onClick={onClose}>{t("app.cancel")}</Button>
        <Button variant="danger" onClick={() => { request?.confirm(); onClose(); }}>
          {request?.action || t("app.delete")}
        </Button>
      </div>
    </Modal>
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
