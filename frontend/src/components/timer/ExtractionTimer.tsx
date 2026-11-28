import { useCallback, useEffect, useRef, useState } from "react";
import {
  Check,
  Maximize2,
  Minimize2,
  Pause,
  Play,
  RotateCcw,
  Square,
  Volume2,
  VolumeX,
} from "lucide-react";
import {
  computeElapsedMs,
  elapsedMsToSeconds,
  formatTimerSeconds,
  type TimerState,
} from "@/lib/calculations";
import type { TimerConvention } from "@/lib/types";
import { useI18n } from "@/i18n";
import { Button, Select } from "@/components/ui/Primitives";

function playChime(frequency = 660, durationMs = 90) {
  try {
    const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sine";
    osc.frequency.value = frequency;
    gain.gain.setValueAtTime(0.08, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + durationMs / 1000);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + durationMs / 1000);
  } catch {
    // Ignore browser audio autoplay restrictions
  }
}

function vibrate(pattern: number | number[]) {
  try {
    if (typeof navigator !== "undefined" && typeof navigator.vibrate === "function") {
      navigator.vibrate(pattern);
    }
  } catch {
    // Ignore on unsupported platforms (Safari iOS)
  }
}

export function ExtractionTimer({
  convention,
  onConventionChange,
  onApplyDuration,
}: {
  convention: TimerConvention;
  onConventionChange: (next: TimerConvention) => void;
  onApplyDuration: (seconds: number) => void;
}) {
  const { t } = useI18n();
  const [timerState, setTimerState] = useState<TimerState>({
    accumulatedMs: 0,
    startedAtMs: null,
  });
  const [displayMs, setDisplayMs] = useState(0);
  const [fullscreen, setFullscreen] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(false);
  const [wakeLockActive, setWakeLockActive] = useState(false);
  const wakeLockRef = useRef<{ release: () => Promise<void> } | null>(null);

  const isRunning = timerState.startedAtMs !== null;

  const acquireWakeLock = useCallback(async () => {
    try {
      const nav = navigator as unknown as {
        wakeLock?: { request: (type: "screen") => Promise<{ release: () => Promise<void> }> };
      };
      if (nav.wakeLock && !wakeLockRef.current) {
        wakeLockRef.current = await nav.wakeLock.request("screen");
        setWakeLockActive(true);
      }
    } catch {
      setWakeLockActive(false);
    }
  }, []);

  const releaseWakeLock = useCallback(async () => {
    try {
      if (wakeLockRef.current) {
        await wakeLockRef.current.release();
        wakeLockRef.current = null;
      }
    } catch {
      // ignore
    } finally {
      setWakeLockActive(false);
    }
  }, []);

  // Recalculate elapsed time from timestamps on animation frame AND on visibilitychange (iOS background safe!)
  useEffect(() => {
    if (!isRunning) {
      setDisplayMs(timerState.accumulatedMs);
      return;
    }

    let rafId = 0;
    const tick = () => {
      setDisplayMs(computeElapsedMs(timerState));
      rafId = window.requestAnimationFrame(tick);
    };
    rafId = window.requestAnimationFrame(tick);

    const handleVisibility = () => {
      setDisplayMs(computeElapsedMs(timerState));
      if (document.visibilityState === "visible") {
        void acquireWakeLock();
      }
    };
    document.addEventListener("visibilitychange", handleVisibility);

    return () => {
      window.cancelAnimationFrame(rafId);
      document.removeEventListener("visibilitychange", handleVisibility);
    };
  }, [isRunning, timerState, acquireWakeLock]);

  useEffect(() => {
    return () => {
      void releaseWakeLock();
    };
  }, [releaseWakeLock]);

  const handleStartOrResume = () => {
    setTimerState((prev) => ({
      accumulatedMs: prev.accumulatedMs,
      startedAtMs: Date.now(),
    }));
    vibrate(15);
    if (soundEnabled) playChime(740, 80);
    void acquireWakeLock();
  };

  const handlePause = () => {
    const now = Date.now();
    setTimerState((prev) => ({
      accumulatedMs: computeElapsedMs(prev, now),
      startedAtMs: null,
    }));
    vibrate(10);
    void releaseWakeLock();
  };

  const handleStopAndApply = () => {
    const now = Date.now();
    const finalMs = computeElapsedMs(timerState, now);
    setTimerState({ accumulatedMs: finalMs, startedAtMs: null });
    setDisplayMs(finalMs);
    vibrate([15, 30, 15]);
    if (soundEnabled) playChime(520, 140);
    void releaseWakeLock();
    if (finalMs > 0) {
      onApplyDuration(elapsedMsToSeconds(finalMs));
    }
    setFullscreen(false);
  };

  const handleReset = () => {
    setTimerState({ accumulatedMs: 0, startedAtMs: null });
    setDisplayMs(0);
    void releaseWakeLock();
  };

  const secondsValue = elapsedMsToSeconds(displayMs);

  const timerBody = (
    <div
      className={
        fullscreen
          ? "fixed inset-0 z-50 flex flex-col justify-between p-6 safe-top safe-bottom"
          : "surface-card rounded-2xl p-5"
      }
      style={fullscreen ? { backgroundColor: "var(--bg-canvas)" } : undefined}
    >
      <div className="flex items-center justify-between gap-2">
        <div>
          <h2 className="text-xs font-semibold uppercase tracking-wider" style={{ color: "var(--text-secondary)" }}>
            {t("timer.title")}
          </h2>
          {wakeLockActive && (
            <span className="text-[11px]" style={{ color: "var(--accent-primary)" }}>
              {t("timer.wakeLockActive")}
            </span>
          )}
        </div>
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setSoundEnabled((v) => !v)}
            aria-label={soundEnabled ? t("timer.soundOn") : t("timer.soundOff")}
            className="min-h-10 min-w-10 grid place-items-center rounded-xl border"
            style={{
              backgroundColor: "var(--bg-subtle)",
              borderColor: "var(--border-subtle)",
              color: soundEnabled ? "var(--accent-primary)" : "var(--text-muted)",
            }}
          >
            {soundEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
          </button>
          <button
            type="button"
            onClick={() => setFullscreen((v) => !v)}
            aria-label={fullscreen ? t("timer.exitFullscreen") : t("timer.fullscreen")}
            className="min-h-10 min-w-10 grid place-items-center rounded-xl border"
            style={{
              backgroundColor: "var(--bg-subtle)",
              borderColor: "var(--border-subtle)",
              color: "var(--text-secondary)",
            }}
          >
            {fullscreen ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Main tabular-nums readout */}
      <div className={`text-center ${fullscreen ? "my-auto py-8" : "py-5"}`}>
        <div
          data-testid="timer-display"
          className={`font-telemetry font-semibold tracking-tight select-none ${
            fullscreen ? "text-7xl sm:text-8xl" : "text-5xl sm:text-6xl"
          }`}
          style={{ color: isRunning ? "var(--accent-warm)" : "var(--text-primary)" }}
        >
          {formatTimerSeconds(displayMs)}
          <span className="text-xl font-normal ml-1" style={{ color: "var(--text-muted)" }}>
            s
          </span>
        </div>

        <div className="mt-4 max-w-xs mx-auto">
          <Select
            aria-label={t("extractions.fields.timerConvention")}
            value={convention}
            onChange={(e) => onConventionChange(e.target.value as TimerConvention)}
          >
            <option value="pump_start">{t("timer.conventions.pump_start")}</option>
            <option value="first_drop">{t("timer.conventions.first_drop")}</option>
            <option value="preinfusion_end">{t("timer.conventions.preinfusion_end")}</option>
            <option value="custom">{t("timer.conventions.custom")}</option>
          </Select>
        </div>
      </div>

      {/* Controls */}
      <div className="flex flex-wrap items-center justify-center gap-2.5">
        {!isRunning ? (
          <Button
            size="lg"
            variant="warm"
            onClick={handleStartOrResume}
            className="flex-1 sm:flex-none min-w-36"
          >
            <Play className="w-4 h-4 fill-current" />
            {displayMs > 0 ? t("timer.resume") : t("timer.start")}
          </Button>
        ) : (
          <Button size="lg" variant="secondary" onClick={handlePause} className="flex-1 sm:flex-none min-w-32">
            <Pause className="w-4 h-4" />
            {t("timer.pause")}
          </Button>
        )}

        {(isRunning || displayMs > 0) && (
          <Button size="lg" variant="primary" onClick={handleStopAndApply} className="flex-1 sm:flex-none min-w-36">
            {isRunning ? <Square className="w-4 h-4 fill-current" /> : <Check className="w-4 h-4" />}
            {isRunning ? t("timer.stop") : t("timer.applyToForm", { seconds: secondsValue })}
          </Button>
        )}

        {displayMs > 0 && (
          <Button size="lg" variant="ghost" onClick={handleReset} aria-label={t("timer.reset")}>
            <RotateCcw className="w-4 h-4" />
          </Button>
        )}
      </div>
    </div>
  );

  return timerBody;
}
