export type Background = "classic" | "town";

export type SystemInfo = {
  launchDate: string;
  version: string;
  uploads: boolean;
  aiEnabled: boolean;
  maxBackupBytes: number;
};

export type Site = {
  siteName: string;
  siteDescription: string;
  siteLogo: string | null;
  siteStartedAt: string | null;
  announcement: string;
  githubUrl: string;
  defaultBackground: Background;
  defaultMusic: boolean;
  friends: { name: string; url: string }[];
};
