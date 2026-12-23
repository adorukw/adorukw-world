import { options } from "@/shared/utils/feedback";

export async function compress(file: File) {
    if (!options.webp || !["image/png", "image/jpeg"].includes(file.type)) return file;
    let bitmap: ImageBitmap | undefined;
    try {
        if (file.type === "image/png") {
            const header = new TextDecoder("latin1").decode(await file.slice(0, 65536).arrayBuffer());
            if (header.includes("acTL") || !header.includes("IDAT")) return file;
        }
        bitmap = await createImageBitmap(file);
        if (bitmap.width * bitmap.height > 24000000) return file;
        const canvas = document.createElement("canvas");
        canvas.width = bitmap.width;
        canvas.height = bitmap.height;
        canvas.getContext("2d")!.drawImage(bitmap, 0, 0);
        const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/webp", 0.9));
        if (blob?.type === "image/webp" && blob.size < file.size)
            return new File([blob], file.name.replace(/\.[^.]*$/, "") + ".webp", { type: blob.type });
    } catch {
        /* 当前浏览器无法转换时沿用原文件。 */
    } finally {
        bitmap?.close();
    }
    return file;
}
