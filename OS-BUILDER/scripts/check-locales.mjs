import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const localeDir = fileURLToPath(new URL("../locales", import.meta.url));
const packs = Object.fromEntries(
  readdirSync(localeDir)
    .filter((file) => file.endsWith(".json"))
    .map((file) => [
      file.slice(0, -5),
      JSON.parse(readFileSync(join(localeDir, file), "utf8")),
    ]),
);
const russian = packs.ru;
if (!russian) {
  console.error("Missing base locale: locales/ru.json");
  process.exit(1);
}
const baseKeys = Object.keys(russian).sort();
const failures = [];

for (const [language, pack] of Object.entries(packs)) {
  const keys = Object.keys(pack).sort();
  const missing = baseKeys.filter((key) => !(key in pack));
  const extra = keys.filter((key) => !(key in russian));
  const blank = keys.filter((key) => typeof pack[key] !== "string" || !pack[key].trim());
  if (missing.length || extra.length || blank.length) {
    failures.push({ language, missing, extra, blank });
  }
}

if (failures.length) {
  console.error(JSON.stringify(failures, null, 2));
  process.exit(1);
}

console.log(`Locale packs valid: ${baseKeys.length} keys (${Object.keys(packs).join(", ")}).`);
