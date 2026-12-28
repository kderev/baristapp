type Forms = readonly [one: string, many: string];

/** "1 tasse" / "3 tasses": French treats zero as singular, English as plural. */
export function countLabel(isFr: boolean, count: number, fr: Forms, en: Forms): string {
  const singular = isFr ? count < 2 : count === 1;
  return `${count} ${(isFr ? fr : en)[singular ? 0 : 1]}`;
}
