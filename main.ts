// main.ts — entrypoint for the News Image v5 front page.
//
// The page itself is entry.png (1024x1024), drawn by draw_ni03v5.py in this
// repo. This program does not draw anything: it proves the PNG next to it is
// exactly the file the renderer produced, then places a copy where the
// harness expects it.
//
// It never trusts the working directory. The image is located through this
// file's own URL, and the destination comes from MAKEFUN_OUTPUT_DIR
// (default /output), so the program behaves the same from any cwd.

import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

// Fingerprint of the entry.png that draw_ni03v5.py rendered in this repo.
// The program refuses to ship any other bytes, so a stale or edited image
// can never be submitted by accident.
const EXPECTED_SHA256 =
  "7e64b9147e0d84c10deecb2962ae83b99182078cd24e405d2ad381cfc59730b0";
const EXPECTED_BYTES = 187215;

function die(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function sha256Hex(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  if (!existsSync(source)) {
    die(`entry.png is missing next to main.ts (${source})`);
  }
  const image = readFileSync(source);

  if (image.length < 33 || !image.subarray(0, 8).equals(PNG_SIGNATURE)) {
    die("entry.png is not a PNG file");
  }
  if (image.subarray(12, 16).toString("ascii") !== "IHDR") {
    die("entry.png has no IHDR chunk where one is expected");
  }
  const width = image.readUInt32BE(16);
  const height = image.readUInt32BE(20);
  if (width > MAX_SIDE || height > MAX_SIDE) {
    die(`entry.png is ${width}x${height}, over the ${MAX_SIDE}px limit`);
  }
  if (image.length > MAX_BYTES) {
    die(`entry.png is ${image.length} bytes, over the 1 MiB limit`);
  }
  if (image.length !== EXPECTED_BYTES) {
    die(
      `entry.png is ${image.length} bytes, expected ${EXPECTED_BYTES} ` +
        "from the renderer",
    );
  }
  if (sha256Hex(image) !== EXPECTED_SHA256) {
    die("entry.png hash does not match the rendered image");
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  copyFileSync(source, target);
  console.log(`wrote ${target} (${width}x${height}, ${image.length} bytes)`);
}

main();
