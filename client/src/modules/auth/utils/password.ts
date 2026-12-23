const MIN = 8;
const MAX = 128;
const lengthHint = `密码长度应为 ${MIN} 至 ${MAX} 个字符`;
export const passwordHint = `${lengthHint}，支持中文、标点、空格和表情，不能全为空白。`;

export function validateNewPassword(value: string, confirmation: string): string {
  // 按 Unicode 码点计数，与后端一致，避免 HTML maxlength 截断表情。
  const length = Array.from(value).length;
  if (length < MIN || length > MAX) return lengthHint;
  if (!value.trim()) return "密码不能全为空白";
  if (value !== confirmation) return "两次输入的密码不一致";
  return "";
}
