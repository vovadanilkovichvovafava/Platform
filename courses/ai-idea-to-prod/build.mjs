// Собирает файл импорта трейла из trail.json и .md-модулей.
// Запуск: node courses/ai-idea-to-prod/build.mjs
// Результат (ai-idea-to-prod.json) загружается в платформе: Контент → Импорт.
import { readFileSync, writeFileSync } from "fs"
import { dirname, join } from "path"
import { fileURLToPath } from "url"

const dir = dirname(fileURLToPath(import.meta.url))
const trail = JSON.parse(readFileSync(join(dir, "trail.json"), "utf8"))

const modules = trail.modules.map(({ file, ...meta }) => ({
  ...meta,
  content: readFileSync(join(dir, file), "utf8").trim(),
}))

const out = join(dir, "ai-idea-to-prod.json")
writeFileSync(out, JSON.stringify({ ...trail, modules }, null, 2) + "\n")
console.log(`${modules.length} модулей → ${out}`)
