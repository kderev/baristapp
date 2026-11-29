import React, { useRef, useState } from "react";
import { Camera, Image as ImageIcon, Trash2 } from "lucide-react";
import { api, getUploadUrl } from "@/lib/api";
import { useI18n } from "@/i18n";
import { useToast } from "./ToastProvider";
import { Button } from "./Primitives";

/** Center-crop an image file cleanly to a 1080x1080 square JPEG/WebP before upload. */
async function cropToSquareFile(file: File): Promise<File> {
  if (typeof createImageBitmap !== "function" && typeof Image === "undefined") {
    return file;
  }
  try {
    const imgUrl = URL.createObjectURL(file);
    try {
      const img = await new Promise<HTMLImageElement>((resolve, reject) => {
        const el = new Image();
        el.onload = () => resolve(el);
        el.onerror = reject;
        el.src = imgUrl;
      });
      const side = Math.min(img.naturalWidth, img.naturalHeight);
      if (!side) return file;
      const sx = Math.floor((img.naturalWidth - side) / 2);
      const sy = Math.floor((img.naturalHeight - side) / 2);
      const target = Math.min(side, 1080);

      const canvas = document.createElement("canvas");
      canvas.width = target;
      canvas.height = target;
      const ctx = canvas.getContext("2d");
      if (!ctx) return file;
      ctx.drawImage(img, sx, sy, side, side, 0, 0, target, target);

      const blob = await new Promise<Blob | null>((resolve) =>
        canvas.toBlob((b) => resolve(b), "image/jpeg", 0.88)
      );
      if (!blob) return file;
      return new File([blob], file.name.replace(/\.[^.]+$/, "") + "_square.jpg", {
        type: "image/jpeg",
      });
    } finally {
      URL.revokeObjectURL(imgUrl);
    }
  } catch {
    return file;
  }
}

export function ImageUpload({
  photoId,
  onChange,
  label,
  squareCrop = true,
}: {
  photoId: string | null;
  onChange: (nextPhotoId: string | null) => void;
  label: string;
  squareCrop?: boolean;
}) {
  const { locale } = useI18n();
  const isFr = locale !== "en";
  const galleryRef = useRef<HTMLInputElement>(null);
  const cameraRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const { notify } = useToast();

  const handleFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const rawFile = e.target.files?.[0];
    if (!rawFile) return;
    setUploading(true);
    try {
      const prepared = squareCrop ? await cropToSquareFile(rawFile) : rawFile;
      const res = await api.uploadImage(prepared);
      onChange(res.id);
    } catch (err) {
      notify(err instanceof Error ? err.message : "Upload failed", "error");
    } finally {
      setUploading(false);
      if (galleryRef.current) galleryRef.current.value = "";
      if (cameraRef.current) cameraRef.current.value = "";
    }
  };

  const url = getUploadUrl(photoId);

  return (
    <div className="flex flex-col gap-2">
      <span className="eyebrow text-[11px]" style={{ color: "var(--text-secondary)" }}>
        {label}
      </span>

      {/* Gallery picker */}
      <input
        ref={galleryRef}
        type="file"
        accept="image/jpeg,image/png,image/webp,image/gif"
        onChange={handleFile}
        className="hidden"
      />
      {/* Direct iPhone / Mobile rear camera capture */}
      <input
        ref={cameraRef}
        type="file"
        accept="image/*"
        capture="environment"
        onChange={handleFile}
        className="hidden"
      />

      {url ? (
        <div
          className="relative rounded-2xl overflow-hidden border w-44 h-44"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <img src={url} alt={label} className="w-full h-full object-cover" />
          <div className="absolute top-2 right-2 flex gap-1.5">
            <Button
              size="sm"
              variant="secondary"
              onClick={() => cameraRef.current?.click()}
              disabled={uploading}
              aria-label={isFr ? "Reprendre une photo" : "Retake photo"}
            >
              <Camera className="w-3.5 h-3.5" />
            </Button>
            <Button
              size="sm"
              variant="danger"
              onClick={() => onChange(null)}
              aria-label={isFr ? "Supprimer la photo" : "Remove photo"}
            >
              <Trash2 className="w-3.5 h-3.5" />
            </Button>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-2.5">
          <button
            type="button"
            onClick={() => cameraRef.current?.click()}
            disabled={uploading}
            className="flex flex-col items-center justify-center gap-1.5 rounded-2xl border border-dashed py-4 px-3 text-xs font-medium cursor-pointer hover:border-[var(--accent-warm)]"
            style={{
              borderColor: "var(--border-strong)",
              backgroundColor: "var(--bg-canvas)",
              color: "var(--text-primary)",
            }}
          >
            <Camera className="w-4 h-4" style={{ color: "var(--accent-warm)" }} />
            <span>{uploading ? "..." : isFr ? "Caméra iPhone" : "Take photo"}</span>
          </button>
          <button
            type="button"
            onClick={() => galleryRef.current?.click()}
            disabled={uploading}
            className="flex flex-col items-center justify-center gap-1.5 rounded-2xl border border-dashed py-4 px-3 text-xs font-medium cursor-pointer hover:border-[var(--accent-warm)]"
            style={{
              borderColor: "var(--border-strong)",
              backgroundColor: "var(--bg-canvas)",
              color: "var(--text-secondary)",
            }}
          >
            <ImageIcon className="w-4 h-4" />
            <span>{uploading ? "..." : isFr ? "Galerie" : "Photo library"}</span>
          </button>
        </div>
      )}
    </div>
  );
}
