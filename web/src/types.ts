// Mirrors src/doomscroll/export.py (schema 3). Keep the two in sync.

export interface Nuance {
  text: string;
  count: number;
}

export interface Insight {
  id: string;
  text: string;
  kind: string;
  count: number;
  sources: string[];
  created: string;
  nuances: Nuance[];
  conflicts: string[];
}

export interface Group {
  name: string | null; // null = Ungrouped
  pinned: boolean;
  related: string[];
  insights: Insight[];
}

export interface Topic {
  path: string;
  title: string;
  area: string;
  insightCount: number;
  postCount: number;
  ungroupedCount: number;
  groups: Group[];
}

export interface Tool {
  id: string;
  name: string;
  whatItIs: string;
  category: string;
  link: string;
  status: string;
  notes: string;
  firstSeen: string;
  mentions: { post: string; claim: string }[];
}

export interface Post {
  id: string;
  url: string;
  author: string;
  title: string;
  summary: string;
  transcript: string;
  note: string;
  saved: string;
  kind: "video" | "image" | "carousel"; // "video" = a reel, a TikTok, any short video
  items: number; // slides in a carousel
  platform: string; // "instagram" | "tiktok"
  platformLabel: string; // "Instagram"
  label: string; // "TikTok · Photo slideshow · 6 slides" (from the platform adapter)
  noun: string; // "TikTok photo slideshow (6 slides)", for prose
  insights: string[];
  tools: string[];
}

export interface VaultData {
  schema: number;
  generated: string;
  stats: { posts: number; insights: number; tools: number; ungrouped: number };
  topics: Topic[];
  tools: Tool[];
  posts: Post[];
}

/** An insight plus where it lives, for cross-screen links. */
export interface LocatedInsight extends Insight {
  topic: Topic;
  group: string | null;
}
