export interface TocItem {
  id: string;
  text: string;
  level: number;
  children: TocItem[];
}

export interface NavItem {
  name: string;
  path: string;
  icon?: string;
}

export interface SocialLink {
  name: string;
  url: string;
  icon?: string;
}
