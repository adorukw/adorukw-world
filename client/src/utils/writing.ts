export function slugify(title: string) {
    return title
        .normalize("NFKC")
        .trim()
        .toLowerCase()
        .replace(/[^\p{L}\p{N}]+/gu, "-")
        .replace(/^-+|-+$/g, "")
        .slice(0, 150);
}

export function lineChanges(before: string, after: string) {
    const a = before.split("\n"),
        b = after.split("\n");
    let first = 0;
    while (first < a.length && first < b.length && a[first] === b[first]) first++;
    let endA = a.length,
        endB = b.length;
    while (endA > first && endB > first && a[endA - 1] === b[endB - 1]) {
        endA--;
        endB--;
    }
    return { line: first + 1, removed: a.slice(first, endA), added: b.slice(first, endB) };
}

export function readDraft<T>(key: string): { form: T; at: string } | null {
    try {
        const result = JSON.parse(localStorage.getItem(key) || "null");
        if (result?.form && Date.now() - Date.parse(result.at) < 7 * 86400000) return result;
        localStorage.removeItem(key);
    } catch {
        /* 允许没有存储空间时手动保存 */
    }
    return null;
}
