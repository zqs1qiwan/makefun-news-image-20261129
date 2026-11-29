// Entry point for the make.fun news-image-20261129 harness (program/v1).
// Copies the pre-built entry.png into the harness output directory.
// Node 22, standard library only.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const repoDir = dirname(fileURLToPath(import.meta.url));
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(outputDir, { recursive: true });
copyFileSync(resolve(repoDir, "entry.png"), resolve(outputDir, "entry.png"));
