import { expect, it } from "vitest";
import { countLabel } from "../src/lib/plural";

it("agrees counts in French and English, including zero", () => {
  const label = (isFr: boolean, n: number) => countLabel(isFr, n, ["tasse", "tasses"], ["cup", "cups"]);
  expect([0, 1, 2].map((n) => label(true, n))).toEqual(["0 tasse", "1 tasse", "2 tasses"]);
  expect([0, 1, 2].map((n) => label(false, n))).toEqual(["0 cups", "1 cup", "2 cups"]);
});
