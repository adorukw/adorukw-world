export type CachedNote = { path: string; text: string; at: number };
let opening: Promise<IDBDatabase> | undefined;
function database() {
    return (opening ??= new Promise((resolve, reject) => {
        const open = indexedDB.open("adoru:notes", 1);
        open.onupgradeneeded = () => open.result.createObjectStore("bodies");
        open.onsuccess = () => resolve(open.result);
        open.onerror = () => reject(open.error);
    }));
}
export async function cacheNote(prefix: string, note: CachedNote) {
    const db = await database();
    await new Promise<void>((resolve, reject) => {
        const tx = db.transaction("bodies", "readwrite");
        tx.oncomplete = () => resolve();
        tx.onabort = () => reject(tx.error);
        tx.objectStore("bodies").put(note, prefix + note.path);
    });
}
async function read<T>(query: (table: IDBObjectStore) => IDBRequest<T>) {
    const db = await database();
    return new Promise<T>((resolve, reject) => {
        const result = query(db.transaction("bodies").objectStore("bodies"));
        result.onsuccess = () => resolve(result.result);
        result.onerror = () => reject(result.error);
    });
}
export const cachedNote = (key: string) => read<CachedNote | undefined>((t) => t.get(key));
export const cachedNotes = (prefix: string) =>
    read<CachedNote[]>((t) => t.getAll(IDBKeyRange.bound(prefix, prefix + "\uffff")));
