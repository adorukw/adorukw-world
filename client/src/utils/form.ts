import type { FormField } from "../types/form.ts";

type Initial = Record<string, unknown> & {
  category?: { id: string } | string;
  tags?: { id: string }[];
  genres?: { id: string }[];
};

// 仅提交表单声明的字段，关联对象在此转换为 ID，避免编辑时丢失已有关系。
export function initialValues(fields: FormField[], row: Initial = {}) {
  const source: Record<string, unknown> = {
    ...row,
    categoryId: typeof row.category === "object" ? row.category?.id : undefined,
    tagIds: row.tags?.map(t => t.id),
    genreIds: row.genres?.map(t => t.id),
  };
  return Object.fromEntries(fields.map(field => {
    const fallback = field.type === "switch" ? false : field.type === "multiSelect" ? []
      : field.type === "number" && field.required ? 0 : "";
    return [field.key, source[field.key] ?? field.defaultValue ?? fallback];
  }));
}

export function validateForm(fields: FormField[], values: Record<string, unknown>) {
  for (const field of fields) {
    const value = values[field.key];
    if (field.required && (value == null || (typeof value === "string" && !value.trim())
        || (Array.isArray(value) && !value.length))) return field.label + "不能为空";
  }
  return "";
}
