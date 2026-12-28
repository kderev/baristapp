import { useCallback, useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import {
  Check,
  Droplet,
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
  formatNumber,
  formatTimerSeconds,
  type TimerState,
} from "@/lib/calculations";
import type { TimerTarget } from "@/lib/insights";
import type { TimerConvention } from "@/lib/types";
import { useI18n } from "@/i18n";

let sharedAudioCtx: AudioContext | null = null;

function getSharedAudioContext(): AudioContext | null {
  try {
    const AudioCtx =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!AudioCtx) return null;
    if (!sharedAudioCtx || sharedAudioCtx.state === "closed") {
      sharedAudioCtx = new AudioCtx();
    }
    if (sharedAudioCtx.state === "suspended") {
      void sharedAudioCtx.resume();
    }
    return sharedAudioCtx;
  } catch {
    return null;
  }
}

function playChime(frequency = 660, durationMs = 90) {
  try {
    const ctx = getSharedAudioContext();
    if (!ctx) return;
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

interface WakeLockSentinelLike {
  release: () => Promise<void>;
  addEventListener?: (type: "release", listener: () => void) => void;
}

export function ExtractionTimer({
  convention,
  onConventionChange,
  onApplyDuration,
  onApplyFirstDrop,
  initialFullscreen = false,
  target = null,
}: {
  convention: TimerConvention;
  onConventionChange: (next: TimerConvention) => void;
  onApplyDuration?: (seconds: number) => void;
  onApplyFirstDrop?: (seconds: number) => void;
  initialFullscreen?: boolean;
  /** Duration of one of the user's own shots. Shown as a landmark, never as a rule. */
  target?: TimerTarget | null;
}) {
  const { locale, t } = useI18n();
  const isFr = locale !== "en";
  const [timerState, setTimerState] = useState<TimerState>({
    accumulatedMs: 0,
    startedAtMs: null,
  });
  const [displayMs, setDisplayMs] = useState(0);
  const [firstDropMs, setFirstDropMs] = useState<number | null>(null);
  const [fullscreen, setFullscreen] = useState(initialFullscreen);
  const [soundEnabled, setSoundEnabled] = useState(false);
  const [wakeLockActive, setWakeLockActive] = useState(false);
  const wakeLockRef = useRef<WakeLockSentinelLike | null>(null);

  const isRunning = timerState.startedAtMs !== null;
  const targetMs = target && target.seconds > 0 ? target.seconds * 1000 : null;
  const pastTarget = targetMs !== null && displayMs >= targetMs;
  const signalledRef = useRef(false);

  // One discreet signal when the landmark is reached.
  useEffect(() => {
    if (!isRunning || !pastTarget || signalledRef.current) return;
    signalledRef.current = true;
    vibrate([20, 40, 20]);
    if (soundEnabled) playChime(990, 160);
  }, [isRunning, pastTarget, soundEnabled]);

  const acquireWakeLock = useCallback(async () => {
    try {
      const nav = navigator as unknown as {
        wakeLock?: { request: (type: "screen") => Promise<WakeLockSentinelLike> };
      };
      if (nav.wakeLock && !wakeLockRef.current) {
        const sentinel = await nav.wakeLock.request("screen");
        wakeLockRef.current = sentinel;
        setWakeLockActive(true);
        sentinel.addEventListener?.("release", () => {
          if (wakeLockRef.current === sentinel) {
            wakeLockRef.current = null;
          }
          setWakeLockActive(false);
        });
      }
    } catch {
      setWakeLockActive(false);
    }
  }, []);

  const releaseWakeLock = useCallback(async () => {
    try {
      if (wakeLockRef.current) {
        const sentinel = wakeLockRef.current;
        wakeLockRef.current = null;
        await sentinel.release();
      }
    } catch {
      // ignore
    } finally {
      setWakeLockActive(false);
    }
  }, []);

  useEffect(() => {
    if (!fullscreen) return;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setFullscreen(false);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      document.body.style.overflow = prevOverflow;
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [fullscreen]);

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

  const handleMarkFirstDrop = () => {
    const nowMs = computeElapsedMs(timerState, Date.now());
    setFirstDropMs(nowMs);
    vibrate(12);
    if (soundEnabled) playChime(880, 60);
    if (onApplyFirstDrop && nowMs > 0) {
      onApplyFirstDrop(elapsedMsToSeconds(nowMs));
    }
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
    if (finalMs > 0 && onApplyDuration) {
      onApplyDuration(elapsedMsToSeconds(finalMs));
    }
    if (firstDropMs != null && firstDropMs > 0 && onApplyFirstDrop) {
      onApplyFirstDrop(elapsedMsToSeconds(firstDropMs));
    }
    setFullscreen(false);
  };

  const handleReset = () => {
    setTimerState({ accumulatedMs: 0, startedAtMs: null });
    setDisplayMs(0);
    setFirstDropMs(null);
    signalledRef.current = false;
    void releaseWakeLock();
  };

  const secondsValue = elapsedMsToSeconds(displayMs);

  // Without a landmark the ring simply turns once a minute.
  const ringShare = targetMs !== null ? Math.min(1, displayMs / targetMs) : (displayMs % 60_000) / 60_000;
  const targetLabel = target
    ? {
        reference: isFr ? "votre référence" : "your reference",
        best: isFr ? "votre meilleure note" : "your best rating",
        last: isFr ? "votre dernière extraction" : "your last shot",
      }[target.kind]
    : "";

  const content = (
    <div
      className={
        fullscreen
          ? "fixed inset-0 z-[65] flex flex-col justify-between px-6 pt-[calc(1.25rem+env(safe-area-inset-top,0px))] pb-[calc(1.5rem+env(safe-area-inset-bottom,0px))] surface-instrument"
          : "surface-instrument rounded-3xl p-5 sm:p-6"
      }
    >
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span
            className={`w-2 h-2 rounded-full ${isRunning ? "animate-pulse-soft" : ""}`}
            style={{ backgroundColor: isRunning ? "#DF9E64" : "rgba(247, 242, 234, 0.25)" }}
          />
          <div>
            <h2 className="text-xs font-semibold text-[#FAF5EE]/75">
              {t("timer.title")}
            </h2>
            {wakeLockActive && (
              <span className="text-xs text-[#DF9E64]">{t("timer.wakeLockActive")}</span>
            )}
          </div>
        </div>
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setSoundEnabled((v) => !v)}
            aria-label={soundEnabled ? t("timer.soundOn") : t("timer.soundOff")}
            className="min-h-9 min-w-9 grid place-items-center rounded-full border border-white/12 bg-white/5 hover:bg-white/12 cursor-pointer"
            style={{ color: soundEnabled ? "#DF9E64" : "rgba(247, 242, 234, 0.55)" }}
          >
            {soundEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
          </button>
          <button
            type="button"
            onClick={() => setFullscreen((v) => !v)}
            aria-label={fullscreen ? t("timer.exitFullscreen") : t("timer.fullscreen")}
            className="min-h-9 min-w-9 grid place-items-center rounded-full border border-white/12 bg-white/5 hover:bg-white/12 text-[#FAF5EE]/75 cursor-pointer"
          >
            {fullscreen ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Precision Instrument Digital Readout */}
      <div className={`text-center ${fullscreen ? "my-auto py-8" : "py-6"}`}>
        <div
          className={`relative mx-auto grid place-items-center aspect-square ${
            fullscreen ? "w-[min(80vw,24rem)]" : "w-60 sm:w-64"
          }`}
        >
          <svg aria-hidden="true" viewBox="0 0 200 200" className="absolute inset-0 -rotate-90">
            <circle cx="100" cy="100" r="92" fill="none" stroke="rgba(255, 244, 230, 0.09)" strokeWidth="7" />
            {ringShare > 0 && (
              <circle
                cx="100"
                cy="100"
                r="92"
                fill="none"
                stroke={pastTarget ? "#A9CFB1" : "#DF9E64"}
                strokeWidth="7"
                strokeLinecap="round"
                pathLength={100}
                strokeDasharray={`${ringShare * 100} 100`}
              />
            )}
          </svg>
          <div className="relative">
            <div
              data-testid="timer-display"
              className={`font-telemetry font-semibold tracking-[-0.04em] select-none leading-none ${
                fullscreen ? "text-7xl sm:text-8xl" : "text-6xl"
              }`}
              style={{ color: isRunning ? "#E8AE78" : "#FAF5EE" }}
            >
              {formatTimerSeconds(displayMs)}
              <span className="text-xl font-normal ml-1 text-[#FAF5EE]/55">s</span>
            </div>
            {target && targetMs !== null && (
              <p className="mt-3 text-sm font-telemetry text-[#FAF5EE]/80" data-testid="timer-target">
                {pastTarget
                  ? `+${formatNumber(elapsedMsToSeconds(displayMs - targetMs), locale)} s`
                  : `${isFr ? "Repère" : "Landmark"} ${formatNumber(target.seconds, locale)} s`}
              </p>
            )}
          </div>
        </div>
        {target && targetMs !== null && (
          <p className="mt-4 text-sm text-[#FAF5EE]/65">
            {isFr ? "Comparé à" : "Compared with"} {targetLabel}
            {pastTarget && ` (${formatNumber(target.seconds, locale)} s)`}
          </p>
        )}

        {firstDropMs != null && (
          <div className="mt-3 inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-telemetry bg-white/10 text-[#F3C395]">
            <Droplet className="w-3.5 h-3.5 fill-current" />
            <span>
              {isFr ? "1re goutte" : "First drop"} · {formatTimerSeconds(firstDropMs)} s
            </span>
          </div>
        )}

        <div className="mt-4 max-w-xs mx-auto">
          <select
            aria-label={t("extractions.fields.timerConvention")}
            value={convention}
            onChange={(e) => onConventionChange(e.target.value as TimerConvention)}
            className="select-field w-full min-h-10 rounded-full pl-4 py-1.5 text-sm border border-white/12 bg-white/[0.06] text-[#FAF5EE]/85 focus:outline-none focus:border-[#DF9E64]"
          >
            <option value="pump_start" className="bg-[#1c1511] text-[#faf5ee]">
              {t("timer.conventions.pump_start")}
            </option>
            <option value="first_drop" className="bg-[#1c1511] text-[#faf5ee]">
              {t("timer.conventions.first_drop")}
            </option>
            <option value="preinfusion_end" className="bg-[#1c1511] text-[#faf5ee]">
              {t("timer.conventions.preinfusion_end")}
            </option>
            <option value="custom" className="bg-[#1c1511] text-[#faf5ee]">
              {t("timer.conventions.custom")}
            </option>
          </select>
        </div>
      </div>

      {/* Tactile Instrument Controls */}
      <div className="flex flex-wrap items-center justify-center gap-2.5">
        {!isRunning ? (
          <button
            type="button"
            onClick={handleStartOrResume}
            className="inline-flex items-center justify-center gap-2 min-h-11 px-7 rounded-full text-sm font-semibold cursor-pointer active:scale-[0.97] hover:opacity-95 flex-1 sm:flex-none min-w-36"
            style={{
              backgroundColor: "#DF9E64",
              color: "#16110D",
              boxShadow: "0 8px 20px -6px rgba(223, 158, 100, 0.5)",
            }}
          >
            <Play className="w-4 h-4 fill-current" />
            {displayMs > 0 ? t("timer.resume") : t("timer.start")}
          </button>
        ) : (
          <>
            {firstDropMs === null && (
              <button
                type="button"
                onClick={handleMarkFirstDrop}
                className="inline-flex items-center justify-center gap-2 min-h-11 px-5 rounded-full text-sm font-semibold cursor-pointer active:scale-[0.97] hover:opacity-95 flex-1 sm:flex-none"
                style={{
                  backgroundColor: "rgba(223, 158, 100, 0.2)",
                  color: "#F3C395",
                  border: "1px solid rgba(223, 158, 100, 0.45)",
                }}
              >
                <Droplet className="w-4 h-4" />
                {isFr ? "1re goutte" : "First drop"}
              </button>
            )}
            <button
              type="button"
              onClick={handlePause}
              className="inline-flex items-center justify-center gap-2 min-h-11 px-5 rounded-full text-sm font-medium border border-white/15 bg-white/10 text-[#FAF5EE] cursor-pointer active:scale-[0.97] hover:bg-white/15"
            >
              <Pause className="w-4 h-4" />
              {t("timer.pause")}
            </button>
          </>
        )}

        {(isRunning || (displayMs > 0 && Boolean(onApplyDuration))) && (
          <button
            type="button"
            onClick={handleStopAndApply}
            className="inline-flex items-center justify-center gap-2 min-h-11 px-6 rounded-full text-sm font-semibold bg-[#FAF5EE] text-[#16110D] cursor-pointer active:scale-[0.97] hover:opacity-90 flex-1 sm:flex-none min-w-36"
          >
            {isRunning ? <Square className="w-3.5 h-3.5 fill-current" /> : <Check className="w-4 h-4" />}
            {isRunning ? t("timer.stop") : t("timer.applyToForm", { seconds: secondsValue })}
          </button>
        )}

        {displayMs > 0 && (
          <button
            type="button"
            onClick={handleReset}
            aria-label={t("timer.reset")}
            className="min-h-11 min-w-11 grid place-items-center rounded-full border border-white/12 bg-white/5 text-[#FAF5EE]/75 hover:bg-white/12 cursor-pointer"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
        )}
      </div>
    </div>
  );

  if (fullscreen && typeof document !== "undefined") {
    return createPortal(content, document.body);
  }
  return content;
}
