import type { MediaUploadResponse } from "./media";

export interface FormField {
  key: string;
  label: string;
  type:
    | "text"
    | "textarea"
    | "select"
    | "multiSelect"
    | "switch"
    | "number"
    | "date"
    | "file"
    | "mediaPicker";
  required?: boolean;
  rows?: number;
  optionsGetter?: () => Promise<{ label: string; value: string; color?: string }[]>;
  placeholder?: string;
  uploadApi?: (file: File) => Promise<MediaUploadResponse>;
  accept?: string;
}
