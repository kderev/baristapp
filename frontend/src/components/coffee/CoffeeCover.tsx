import { useId, useMemo } from "react";
import { getUploadUrl } from "@/lib/api";
import { coffeePalette, hashSeed } from "@/lib/coffeePalette";

/** Small seeded generator: the same coffee always draws the same landscape. */
function seeded(seed: number) {
  let state = seed || 1;
  return () => {
    state = Math.imul(state ^ (state >>> 15), 2246822507) >>> 0;
    state = (state + 0x6d2b79f5) >>> 0;
    return ((state ^ (state >>> 13)) >>> 0) / 4294967296;
  };
}

function ridge(rand: () => number, top: number, swing: number): string {
  const ys = Array.from({ length: 5 }, () => top + (rand() - 0.5) * swing);
  let d = `M0 ${ys[0].toFixed(1)}`;
  for (let i = 1; i < ys.length; i += 1) {
    const x = i * 100;
    d += ` C${x - 50} ${ys[i - 1].toFixed(1)} ${x - 50} ${ys[i].toFixed(1)} ${x} ${ys[i].toFixed(1)}`;
  }
  return d;
}

/** The user's photo when there is one, otherwise a landscape coloured by the coffee's flavour notes. */
export function CoffeeCover({
  coffeeId,
  notes,
  photoId,
  className = "",
}: {
  coffeeId: string;
  notes?: string[] | null;
  photoId?: string | null;
  className?: string;
}) {
  const gradientId = useId();
  const photoUrl = getUploadUrl(photoId);
  const palette = coffeePalette(coffeeId, notes);
  const art = useMemo(() => {
    const rand = seeded(hashSeed(coffeeId));
    return {
      sunX: 235 + rand() * 105,
      sunY: 62 + rand() * 38,
      sunR: 34 + rand() * 16,
      ridges: [ridge(rand, 128, 46), ridge(rand, 162, 44), ridge(rand, 198, 34)],
    };
  }, [coffeeId]);

  if (photoUrl) {
    return <img src={photoUrl} alt="" className={`object-cover ${className}`} />;
  }

  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 400 240"
      preserveAspectRatio="xMidYMid slice"
      className={className}
      style={{ backgroundColor: palette.mid }}
    >
      <defs>
        <linearGradient id={gradientId} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor={palette.mid} />
          <stop offset="1" stopColor={palette.light} />
        </linearGradient>
      </defs>
      <rect width="400" height="240" fill={`url(#${gradientId})`} />
      <circle cx={art.sunX} cy={art.sunY} r={art.sunR * 1.7} fill={palette.glow} opacity="0.16" />
      <circle cx={art.sunX} cy={art.sunY} r={art.sunR} fill={palette.glow} />
      {art.ridges.map((d, i) => (
        <g key={d}>
          <path
            d={`${d} V240 H0 Z`}
            fill={[palette.light, palette.mid, palette.base][i]}
            opacity={i === 0 ? 0.85 : 1}
          />
          {[9, 18, 27].map((dy) => (
            <path
              key={dy}
              d={d}
              transform={`translate(0 ${dy})`}
              fill="none"
              stroke={palette.glow}
              strokeWidth="0.8"
              opacity="0.2"
            />
          ))}
        </g>
      ))}
    </svg>
  );
}
