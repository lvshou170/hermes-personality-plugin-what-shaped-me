// Use the desktop checkout's pinned esbuild without installing any npm packages.
const { createRequire } = require("node:module")
const { readFileSync, writeFileSync } = require("node:fs")
const path = require("node:path")
const req = createRequire(path.join(process.argv[2], "package.json"))
const esbuild = req("esbuild")
const input = readFileSync(path.join(__dirname, "panel.jsx"), "utf8")
const { code } = esbuild.transformSync(input, {loader:"jsx", jsx:"automatic", format:"esm", charset:"utf8", target:"es2021"})
const output = path.join(__dirname, "..", "desktop-v1", "desktop", "plugin.js")
if (process.argv.includes("--check")) {
    if (readFileSync(output,"utf8") !== code) throw new Error("Rebuild desktop/plugin.js from panel.jsx")
} else {
    writeFileSync(output, code)
}
console.log("Panel compiled with esbuild",esbuild.version)
