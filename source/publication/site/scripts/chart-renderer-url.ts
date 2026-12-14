import { fileURLToPath, URL } from "node:url";
import type { Plugin } from "vite";

const moduleId = "virtual:chart-renderer-url";
const sourcePath = "src/lib/chart-registration.ts";

export const chartRendererUrl = (base: string, mode: "dev" | "build" | "ssr"): Plugin => ({
  name: "chart-renderer-url",
  resolveId(id) {
    if (id === moduleId) return `\0${moduleId}`;
  },
  load(id) {
    if (id !== `\0${moduleId}`) return;
    if (mode === "ssr") return 'export default ""';
    if (mode === "dev") return `export default ${JSON.stringify(base + sourcePath)}`;

    // Export the emitted entry's URL so a failed import can be retried with a new URL.
    const renderer = this.emitFile({
      type: "chunk",
      id: fileURLToPath(new URL(`../${sourcePath}`, import.meta.url)),
      preserveSignature: "strict",
    });
    return `export default import.meta.ROLLUP_FILE_URL_${renderer}`;
  },
});
