export interface SearchResultItem {
  id: string;
  type: "post" | "dex" | "media";
  title: string;
  slug: string;
  description: string | null;
  coverImage: string | null;
  createdAt: string | null;
  matchedFields: string[];
  entityData: Record<string, any>;
}
