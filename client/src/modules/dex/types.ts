export type DexGenreResponse = {
  id: string;
  name: string;
  slug: string;
  color?: string;
};

export type DexGenreCreate = {
  name: string;
  slug: string;
  color?: string;
};

export type DexGenreUpdate = {
  name?: string;
  slug?: string;
  color?: string;
};

export type DexCategory =
  "anime" | "movie" | "tv" | "game" | "book" | "music" | "other";

export type DexStatus = "planned" | "in_progress" | "paused" | "completed" | "dropped";

export interface DexCategoryInfo {
  id: DexCategory;
  name: string;
  slug: string;
  icon: string;
  color: string;
  bgColor: string;
}

export interface DexStatusInfo {
  id: DexStatus;
  name: string;
  slug: string;
  icon: string;
  color: string;
}

export interface DexResponse {
  details?: Record<string, string | number>;
  id: string;
  slug: string;
  title: string;
  originalTitle?: string;
  coverImage: string;
  category: DexCategory;
  status: DexStatus;
  rating: number | null;
  favorite: boolean;
  coverAlt?: string | null;
  progress?: number | null;
  progressTotal?: number | null;
  progressUnit?: string;
  platform?: string;
  country?: string;
  sourceUrl?: string;
  privateNote?: string;
  startDate?: string;
  finishDate?: string;
  comment?: string;
  summary?: string;
  creator?: string;
  year?: number;
  genres?: DexGenreResponse[];
}

export type DexCardData = Pick<DexResponse,
  "id" | "slug" | "title" | "category" | "status" | "coverImage" | "rating"
  | "coverAlt" | "favorite" | "progress" | "progressTotal" | "progressUnit" | "platform" | "country" | "originalTitle" | "creator" | "year"
>;

export type DexArchiveResponse = DexCardData & {
  createdAt: string | null;
  startDate: string | null;
  finishDate: string | null;
  genres: DexGenreResponse[];
};

export type DexCreate = Omit<DexResponse, "id" | "genres" | "coverAlt" | "favorite" | "rating"> & {
  favorite?: boolean;
  rating?: number | null;
  genreIds?: string[];
};

export type DexUpdate = Partial<DexCreate>;

export interface DexStats {
  total: number;
  byCategory: Record<string, number>;
  byStatus: Record<string, number>;
  ratedCount: number;
  averageRating: number | null;
}
