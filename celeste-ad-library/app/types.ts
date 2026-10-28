export type AdCopy = { primary: string; headline: string; description: string };
export type CopyVariation = { sourceAdId: string; sourceBrand: string; sourceTitle: string; sourceUrl: string; copy: AdCopy };
type VariationSet = { copyVariations: CopyVariation[]; copyVariationFocus: string };
export type Version = { id: string; label: string; image: string | null; copy: AdCopy; prompt: string; promptNote: string; note: string; archived: boolean };
export type Card = VariationSet & { id: string; original: string | null; generated: string | null; copy: AdCopy; versions: { id: string; label: string; image: string | null; copy: AdCopy }[]; headline: string; description: string };
export type Ad = VariationSet & {
  id: string; brand: string; format: string; title: string; batch: string; adSet?: string;
  sourceId: string; sourceUrl: string; days: number | null; started: string | null;
  sourceLive: boolean | null; original: string | null; originalCopy: AdCopy; adaptedCopy: AdCopy;
  versions: Version[]; cards: Card[]; rank: number | null; note: string;
  status: "review" | "pending" | "attention"; session: string; sessionId: string;
};
export type LibraryData = { syncedAt: string; ads: Ad[]; notice: string; shortfalls: {name: string; selected: number; requested: number; reason: string}[] };
