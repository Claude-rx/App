// Copies the runner bridge into public/runner/ so the deployed console serves
// the exact files the tests cover (/runner/openart_runner.py, /runner/openart_fetch.py).
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const out = join(root, "public", "runner");
mkdirSync(out, { recursive: true });
for (const file of ["openart_runner.py", "openart_fetch.py"]) {
  copyFileSync(join(root, "runner", file), join(out, file));
}
console.log("[sync-runner] public/runner is up to date");
