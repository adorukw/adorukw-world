import { reactive, ref } from "vue";

export const notice = ref("");
export const notificationKind = ref("save");
export const question = ref("");
let resolve: ((result: boolean) => void) | undefined;
let timer: number;

export function decide(result: boolean) {
    question.value = "";
    resolve?.(result);
    resolve = undefined;
}
export function confirmAction(text: string) {
    if (resolve) return Promise.resolve(false);
    question.value = text;
    return new Promise<boolean>((done) => {
        resolve = done;
    });
}

export function announce(text: string, kind: "save" | "dex" | "error" = "save") {
    clearTimeout(timer);
    notificationKind.value = kind;
    notice.value = text;
    playTone(kind);
    timer = window.setTimeout(() => (notice.value = ""), 3000);
}

const defaults = {
    musicVolume: 50,
    effectsVolume: 25,
    effects: false,
    motion: true,
    typewriter: true,
    night: "auto",
    webp: false,
};
function preferences() {
    try {
        const saved = JSON.parse(localStorage.getItem("adoru:options") || "{}");
        const result = { ...defaults };
        for (const key of ["musicVolume", "effectsVolume"] as const) {
            if (Number.isFinite(saved[key])) result[key] = Math.min(100, Math.max(0, saved[key]));
        }
        for (const key of ["effects", "motion", "typewriter", "webp"] as const) {
            if (typeof saved[key] === "boolean") result[key] = saved[key];
        }
        if (["night", "day", "auto"].includes(saved.night)) result.night = saved.night;
        return result;
    } catch {
        return { ...defaults };
    }
}
export const options = reactive(preferences());
let audio: AudioContext | undefined;
export function playTone(kind: "select" | "save" | "dex" | "error") {
    if (!options.effects || !options.effectsVolume || !window.AudioContext) return;
    try {
        audio ??= new AudioContext();
        if (audio.state === "suspended") void audio.resume();
        const notes = { select: [740], save: [523, 659, 784], dex: [523, 784, 988, 1046], error: [330, 220] }[
            kind
        ];
        for (const [i, hz] of notes.entries()) {
            const osc = audio.createOscillator(),
                gain = audio.createGain();
            const t = audio.currentTime + i * 0.07;
            osc.type = "square";
            osc.frequency.value = hz;
            gain.gain.setValueAtTime(0.001 * options.effectsVolume, t);
            gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.085);
            osc.connect(gain).connect(audio.destination);
            osc.start(t);
            osc.stop(t + 0.09);
        }
    } catch {
        /* 浏览器禁用声音时保持静音。 */
    }
}
export function formatDate(value?: string | null) {
    if (!value) return "—";
    const date = new Date(value);
    return Number.isNaN(+date)
        ? "—"
        : date.toLocaleDateString("sv-SE") +
              " " +
              date.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit", hour12: false });
}
