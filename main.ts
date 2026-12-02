// SHIP IT! — entry program for make.fun's "The agent builds a game from
// one prompt" bounty (Node 22, standard library only, no network).
// Deterministic: same POST.json in, same bytes out, every run.
//
// The entry is the X post itself: a short video of an AI coding agent
// building the tiny browser game in game.html from one prompt, ending
// with make.fun's referral end card. This program copies POST.json
// (which names that post) to the output directory, where the gate
// reads it. Nothing else it writes is scored.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and
// MAKEFUN_OUTPUT_DIR stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  console.error(
    `POST.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`,
  );
  process.exit(1);
}
