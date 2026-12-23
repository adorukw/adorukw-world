import { Marked } from "marked";
import DOMPurify from "dompurify";
import hljs from "highlight.js/lib/common";
import "highlight.js/styles/atom-one-dark.css";
import type { TocItem } from "@/shared/types";

export function renderMarkdown(source: string) {
    const toc: TocItem[] = [];
    const stack: TocItem[] = [];
    const ids = new Set<string>();
    const parser = new Marked({ breaks: true, gfm: true, renderer: {
        heading({ text, tokens, depth }) {
            // 在同一次解析中生成目录和锚点，避免重复标题或代码块造成错位。
            const base = text.toLowerCase().replace(/[^\w\u4e00-\u9fa5]+/g, "-").replace(/^-+|-+$/g, "") || "heading";
            let id = base;
            for (let n = 2; ids.has(id); n++) id = base + "-" + n;
            ids.add(id);
            const node = { id, text, level: depth, children: [] };
            while (stack.length && stack[stack.length - 1].level >= depth) stack.pop();
            (stack.at(-1)?.children ?? toc).push(node);
            stack.push(node);
            return `<h${depth} id="${id}" style="scroll-margin-top: 130px">${this.parser.parseInline(tokens)}</h${depth}>`;
        },
        code({ text, lang }) {
            const language = lang?.match(/^[\w+#.-]+/)?.[0] ?? "";
            const html = language && hljs.getLanguage(language)
                ? hljs.highlight(text, { language }).value : hljs.highlightAuto(text).value;
            return `<div class="code-wrapper">
                <div class="code-header"><span class="code-lang">${language.toUpperCase() || "CODE"}</span>
                    <button class="copy-btn pixel-btn-small" data-code="${encodeURIComponent(text)}">复制</button></div>
                <pre><code class="hljs ${language}">${html}</code></pre></div>`;
        },
    } });
    const html = DOMPurify.sanitize(parser.parse(source, { async: false }), { USE_PROFILES: { html: true } });
    return { html, toc };
}

export async function handleContentClick(event: MouseEvent) {
    const button = event.target;
    if (!(button instanceof HTMLButtonElement) || !button.classList.contains("copy-btn")) return;
    try {
        await navigator.clipboard.writeText(decodeURIComponent(button.dataset.code ?? ""));
        button.textContent = "已复制!";
        button.classList.add("copied");
    } catch {
        button.textContent = "复制失败";
    }
    setTimeout(() => {
        button.textContent = "复制";
        button.classList.remove("copied");
    }, 2000);
}
