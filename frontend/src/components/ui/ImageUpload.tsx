import React, { useRef, useState } from "react";
import { Camera, Trash2, Upload } from "lucide-react";
import { api, getUploadUrl } from "@/lib/api";
import { useToast } from "./ToastProvider";
import { Button } from "./Primitives";

export function ImageUpload({
  photoId,
  onChange,
  label,
}: {
  photoId: string | null;
  onChange: (nextPhotoId: string | null) => void;
  label: string;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const { notify } = useToast();

  const handleFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const res = await api.uploadImage(file);
      onChange(res.id);
    } catch (err) {
      notify(err instanceof Error ? err.message : "Upload failed", "error");
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  };

  const url = getUploadUrl(photoId);

  return (
    <div className="flex flex-col gap-2">
      <span className="text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
        {label}
      </span>
      <input
        ref={inputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp,image/gif"
        onChange={handleFile}
        className="hidden"
      />
      {url ? (
        <div className="relative rounded-2xl overflow-hidden border max-w-xs" style={{ borderColor: "var(--border-subtle)" }}>
          <img src={url} alt={label} className="w-full h-40 object-cover" />
          <div className="absolute top-2 right-2 flex gap-1.5">
            <Button
              size="sm"
              variant="secondary"
              onClick={() => inputRef.current?.click()}
              disabled={uploading}
              aria-label="Replace photo"
            >
              <Upload className="w-3.5 h-3.5" />
            </Button>
            <Button
              size="sm"
              variant="danger"
              onClick={() => onChange(null)}
              aria-label="Remove photo"
            >
              <Trash2 className="w-3.5 h-3.5" />
            </Button>
          </div>
        </div>
      ) : (
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          disabled={uploading}
          className="flex items-center justify-center gap-2 rounded-2xl border border-dashed py-5 px-4 text-sm cursor-pointer hover:border-[var(--accent-primary)]"
          style={{
            borderColor: "var(--border-strong)",
            backgroundColor: "var(--bg-subtle)",
            color: "var(--text-secondary)",
          }}
        >
          <Camera className="w-4 h-4" />
          <span>{uploading ? "..." : label}</span>
        </button>
      )}
    </div>
  );
}
