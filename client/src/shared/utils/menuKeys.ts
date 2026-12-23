// 只响应当前控件内的方向键，保留 Tab、组合键和输入框的原生行为。
export function moveFocus(event: KeyboardEvent, selector: string, grid = false) {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || event.defaultPrevented) return;
    if (!event.key.startsWith("Arrow")) return;
    const container = event.currentTarget as HTMLElement;
    const items = Array.from(container.querySelectorAll<HTMLElement>(selector));
    const index = items.indexOf(event.target as HTMLElement);
    if (index < 0) return;
    const columns = grid ? getComputedStyle(container).gridTemplateColumns.split(" ").length : 1;
    const steps: Record<string, number> = {
        ArrowLeft: -1, ArrowRight: 1, ArrowUp: -columns, ArrowDown: columns,
    };
    const step = steps[event.key];
    if (!step) return;
    event.preventDefault();
    const target = index + step;
    if (Math.abs(step) > 1 && (target < 0 || target >= items.length)) return;
    items[(target + items.length) % items.length]?.focus();
}
