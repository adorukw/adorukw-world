export type Document = { title: string; url: string; body: string };
export function retrieve(input: string, documents: Document[]) {
    const terms = [
        ...new Set(
            input
                .trim()
                .toLowerCase()
                .split(/[\s,，]+/)
                .filter(Boolean),
        ),
    ];
    if (!terms.length || terms.length > 12 || input.length > 200) return [];
    return documents
        .flatMap((doc) => {
            const title = doc.title.toLowerCase(),
                body = doc.body.toLowerCase();
            let score = 0,
                start = Infinity;
            for (const term of terms) {
                const at = body.indexOf(term);
                if (at < 0 && !title.includes(term)) return [];
                if (at >= 0) start = Math.min(start, at);
                score += (title.includes(term) ? 6 : 0) + (at >= 0 ? 1 : 0);
            }
            const from = Number.isFinite(start) ? Math.max(0, start - 90) : 0;
            const text =
                (from ? "…" : "") +
                doc.body.slice(from, from + 420).trim() +
                (doc.body.length > from + 420 ? "…" : "");
            return [{ title: doc.title, url: doc.url, text, score }];
        })
        .sort((a, b) => b.score - a.score || a.title.localeCompare(b.title, "zh"));
}
