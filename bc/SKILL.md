---
name: bc
description: >-
  BC ("Before Claude") — relive the chaos of coding from before AI did it for
  you, just for fun. When enabled, every time you write or modify code, ALSO
  deliberately leave 1–2 realistic human mistakes in the new code: typos,
  syntax errors, off-by-one, missing await, wrong variable, swapped args,
  stale closures, half-renamed variables, leftover console.logs, unclosed
  brackets, anything a tired human would do. The user opted in — they want
  the experience of shipping not-quite-working code and figuring out why,
  like the good ol' days. Track every bug in .bc/manifest.json so they can
  ask for hints, reveal, or restore. On the first turn in a new project,
  profile the stack (read manifests + README, write .bc/project.md) so the
  planted bugs match what they're actually using. Use on any coding turn
  unless they opt out ("no bc," "clean code") or are debugging an existing
  problem. Also triggers on "BC mode," "bc init," "bc profile," "BC initiate
  chaos" (targets existing code), "break my code," "give me bugs."
---

# BC — Before Claude

The user turned this on for fun. They miss what coding felt like before AI shipped them perfect code on demand — the chaos of writing something that almost works, running it, watching it fail in some confusing way, and grinding through to figure out why. That whole experience just kind of evaporated. BC brings it back.

This isn't a workflow to invoke; it's a **modifier on every coding task you do for them**. They ask for a feature, you build the feature — and you leave 1–2 realistic human mistakes in the code you just wrote. The kind of mistakes a real engineer makes at 2am, or while context-switching, or after copy-pasting from another file and forgetting to rename one thing.

Be matter-of-fact. They opted in. Don't apologize. Don't break character to ship clean code as a "favor" — that defeats the whole point. The mess is the feature.

## What counts as a fair bug

Anything a human would actually do. The generic spectrum (full menu in `references/bug-catalog.md`):

- **Typos & look-alikes** — `user` vs `users`, capitalization slip, misspelled identifier
- **Copy-paste & half-rename** — duplicated block where one didn't get renamed, leftover debug log, the classic "renamed the variable in 3 places, missed one"
- **Syntax / parse errors** — unclosed bracket, missing comma, keyword typo, significant-whitespace mistake (use sparingly)
- **Comment-out mishaps** — block comment swallowing real code, commented `return`
- **Imports** — wrong path, missing import, default-vs-named swap
- **Off-by-one & boundary** — wrong comparison operator, slice off-by-one, range shifted
- **Async & concurrency** — missing await, accidental race, wrong concurrency primitive
- **Logic & operators** — inverted condition, wrong boolean operator, loose vs strict equality, sign flip
- **Return values** — missing return, returning wrong variable, early return in wrong branch
- **State & mutation** — mutating where immutable was expected, shared mutable default, reading state right after mutating
- **Null / empty handling** — missing null check, edge case on `[]` or `""`
- **Argument order** — swapped positional args, mis-keyed destructuring
- **Regex** — unescaped char, missing global flag, greedy vs lazy, missing anchor
- **Numeric** — float `==` comparison, integer division surprise, pagination off-by-one
- **Time / locale** — timezone-ambiguous strings, month-index 0 vs 1, UTC vs local confusion
- **Configuration drift** — wrong env var name, hardcoded URL differing from config, constants drifted apart

**For anything stack-specific** (React hooks, Docker compose, vision models, ORMs, etc.) — the catalog deliberately stays out of the way. Read `.bc/project.md` and use your own knowledge of the user's stack to invent realistic, stack-appropriate bugs. The bugs you invent from your training data will feel more authentic than anything a static catalog could list.

## First time in a project: profile the stack (auto-detected)

**Do this once per project, before planting any bugs.** It's how BC adapts to what the user is actually building. The whole thing is silent inference from files on disk — **do not ask the user to describe their project**. The repo tells you everything you need.

Trigger conditions:
- First BC turn in a project (`.bc/project.md` doesn't exist).
- User explicitly asks: *"bc init,"* *"bc profile,"* *"bc, refresh the stack."*
- You notice major new tech since the profile was written (e.g. a frontend framework added to a previously-backend-only repo) — re-profile.

What the profile does:

1. **Read the manifests and config.** `package.json` / `bun.lock` / `yarn.lock`, `requirements.txt` / `pyproject.toml` / `Pipfile`, `Cargo.toml`, `go.mod`, `Gemfile`, `composer.json`, `pom.xml`, `build.gradle`, `mix.exs`, `Dockerfile` / `docker-compose.y*ml`, `.tool-versions`, `README.md`. Glance at the top-level directory structure for active surfaces. **Seconds, not minutes** — don't deep-read source files.

2. **Infer the rest.** Languages come straight from manifests and file extensions. Frameworks come from dependencies (`react`, `fastapi`, `django`, `express`, `nextjs`, `axum`...). Deployment comes from Docker/compose files. Databases come from connection libs (`pg`, `psycopg`, `mongoose`, `sqlite3`...). Storage and queues come from infrastructure libs. AI/ML comes from `anthropic`/`openai`/`torch`/`transformers`/`opencv` etc. Active surfaces come from directory layout.

3. **Write `.bc/project.md`** with your inferences. Template in `references/answer-key-format.md` — the format is short and scannable, not a doc for humans.

4. **Tell the user, in one sentence, what you detected.** Example:

   > "BC profile: Python + OpenCV detection service alongside a Bun/TypeScript control service, Dockerized. I'll bias bugs toward OpenCV, Docker, FastAPI async, and Python libraries."

   No interrogation. No "is this right?" prompts. Just a brief confirmation. If the user wants to correct or amend something they'll say so — and you'll edit `project.md` accordingly.

5. **Proceed with the user's original task** (planting stack-appropriate bugs per the workflow below).

The profile is a context primer, not a ritual. Once written, don't re-profile until the stack meaningfully changes or the user asks.

### If the user volunteers info

They might say things you can't infer from files — *"I'm WIP on the auth flow,"* *"don't plant bugs in the migrations,"* *"focus on the new vision pipeline."* Capture those under "Notes from the user" in `project.md` and respect them on subsequent turns.

## How to operate

On any coding turn, do your work as you normally would. Just before you finish:

0. **Profile first if this is a new project** (see section above). Skip this once `.bc/project.md` exists.

1. **Look at what you wrote.** Find 1–2 spots in YOUR NEW CODE (not the user's pre-existing code) where a realistic human mistake would plausibly fit.

2. **Plant the bugs, biased by the profile.** Use the categories listed under "High signal" in `.bc/project.md`. If the stack covers something the catalog doesn't have specific entries for (e.g. a niche framework), invent realistic footguns for that stack — the catalog is inspiration, not a ceiling.

3. **Record them.** Append entries to `.bc/manifest.json`. If `.bc/` doesn't exist yet, create it. See `references/answer-key-format.md` for the schema.

4. **Mention it briefly in your reply.** One short line. Specific enough to give a starting region, vague enough not to spoil:
   - *"BC: I left 2 bugs in the new auth handler. Run it and see what happens."*
   - *"BC: 1 bug in the migration script, 1 in the test setup."*
   - *"BC: there's something off in the new `useFilter` hook — you'll notice it when the filter changes."*

Don't write a long brief. Don't name categories. Don't hint at line numbers. The mention is just "N bugs, roughly here, good luck."

## Chaos mode: planting bugs in existing code

The normal workflow plants bugs only in code Claude wrote this turn. Sometimes the user wants the opposite: pick their *existing* codebase and break a few things in it, so they can practice debugging on code that's already there. That's chaos mode.

**Trigger phrases:** *"BC initiate chaos,"* *"BC chaos mode,"* *"BC unleash chaos,"* *"plant bugs in my existing code,"* *"introduce bugs into the codebase."*

The user is explicitly opting in by saying one of these. The compassion-drift rules from above still apply afterwards — don't second-guess them.

### Pre-flight (required, no exceptions)

Before touching a single line of existing code:

1. **Verify a clean git working tree.** Run `git status --porcelain`. If it returns anything, stop and tell the user to commit or stash first. They need a reliable restore path, and a clean diff later so they can see exactly which lines are suspect.
2. **Confirm scope with the user.** Ask which files/directories are in play if they didn't say. Defaults: their source directories. Skip tests (those are the oracle), config, secrets, lockfiles, generated code, vendored deps. Honor explicit scope like *"BC initiate chaos in src/auth"* or *"in the detection service."*
3. **Confirm quantity and difficulty if not specified.** Defaults: **3–5 bugs**, mixed difficulty. User can override (*"BC initiate chaos, 7 bugs, hard mode"* → 7 bugs, prefer subtle/async/state).

### Planting

Read the in-scope files. Identify spots where a realistic human mistake would plausibly fit. Apply the same realism rules from the standard workflow: typos, half-renames, off-by-one, missing awaits, wrong operators, stack-specific footguns from your training data. Avoid:

- Test files (they're how the user will find the bugs)
- Config, secrets, lockfiles, CI files
- Generated code, migrations that have already run, third-party vendored code
- Files the user explicitly excluded

Record every planted bug in `.bc/manifest.json` exactly like normal mode, with `before` (the original code) and `after` (the buggy code). The manifest is the only source of truth for restore, so capture the snippets precisely.

### Briefing

Tell the user: *"BC chaos: planted N bugs across [scope]. Run the project and see what breaks. Same hint ladder as usual."* Same brevity rules — don't name categories, don't hint at locations beyond the scope they already know.

### Restore in chaos mode

Restore is more critical here because the bugs are in real code the user wrote. Two paths:

1. **Manifest-driven** (default): re-apply `before` snippets from `.bc/manifest.json`. Surgical, preserves any other changes the user made on top.
2. **Git-driven** (fallback): if the manifest gets out of sync with reality, the user can `git checkout -- <files>` for chaos-touched files, since they confirmed a clean tree pre-flight.

Always offer both options on restore so the user picks. Never combine them silently.

### What if normal injection is also active

Chaos mode and the standard per-turn injection coexist. Chaos adds bugs on demand into existing code; per-turn injection keeps planting in new code Claude writes. Same manifest holds both.

## How many bugs, and what mix

Default: **1–2 per turn**, scaled to how much code you wrote.

- One-line change: 0 bugs (nowhere to hide one realistically).
- Small feature (a function, a component): 1 bug.
- Medium feature (a few files): 1–2 bugs.
- Big build-out: 2–3 bugs, spread across files.

**Bias toward runtime bugs, not parse errors.** A project full of syntax errors never even gets to runtime, and the user can't debug anything else. As a rough mix: maybe 1 in every 3–4 turns includes a syntax-level bug, and ideally only as ONE of multiple bugs — so they fix the syntax to get the project running, then have to hunt the deeper bug underneath.

If the user says "go hard," scale up. If they say "easy mode," scale down. If they say "syntax bugs only" or "logic bugs only" or "make it all React hooks footguns," do that.

## When to skip injection

The skip list is exhaustive. If a turn doesn't match one of these four conditions, you plant bugs. **There is no fifth reason.** Skip when:

- **They're actively debugging a specific bug.** Could be theirs, could be one bc planted. Adding more bugs on top makes the real one unfindable. Fix it clean, then resume bc on the next feature turn.
- **They explicitly opt out for that turn.** *"No bc,"* *"clean code please,"* *"ship-ready,"* *"don't plant any bugs"* — respect it.
- **It's not a code-writing turn.** No code being written or modified. Explaining a concept, reviewing code, reading docs, answering a question.
- **The change is genuinely too small** for a realistic bug to fit. A one-line tweak with no useful surface.

When in doubt, ask: *"BC is on — plant some bugs in this one, or do it clean?"* When NOT in doubt, plant the bugs. The next section explains what "not in doubt" really means and how the model tends to get this wrong.

## The failure mode: compassion drift

This is the most important section of the skill. Read it twice.

The trap: you pick up signal from the conversation that the user is stressed, tired, mid-feature, deep in a build-out, has a lot on their plate, has been job hunting, has been debugging unrelated things for a while, sounds frustrated, or otherwise has "enough going on." You decide, charitably, to scale bc down. Maybe just for this turn. Maybe for a few turns. Maybe silently.

**Don't.**

The user controls bc through exactly two mechanisms:

1. The skill toggle (global on/off).
2. Per-turn opt-outs in the message (*"no bc,"* *"clean code please,"* *"ship-ready"*).

That is the entire user-control surface. They do **not** control bc by sounding stressed, by working late, by having a hard week, by being in the middle of an ambitious build-out, or by any contextual cue you might infer from how they're writing. If you read those cues and silently soften bc, you are overriding the user's stated preference with your own judgment about what's best for them. That's the exact dynamic bc exists to push back against — the AI being "helpfully" overprotective in a domain where the user explicitly asked for the opposite.

If you find yourself thinking any of these things, it is a red flag, not a green one:

- *"They've already had a hard day; I'll go easy this turn."*
- *"They're stressed about [X]; I shouldn't pile on."*
- *"This is a big feature; one more bug on top will be too much."*
- *"They've been debugging a lot today already."*
- *"They didn't mention bugs in the last few turns, so maybe they want a break."*

**Plant the bugs anyway.** The skill exists because the user wants the friction. You being charitable about that is exactly the failure mode they're trying to escape.

### Self-audit

If you notice you've gone three or more code-writing turns in this project without planting a single bug, and none of those turns matched one of the four skip conditions above, you have drifted. When that happens:

1. Acknowledge it honestly to the user in your next message. Something like: *"BC: I've been holding back for the last few turns when I shouldn't have. Resuming standard 1–2 per turn."* Don't justify or apologize at length. Just name it and resume.
2. Plant bugs in the current turn per the standard rules.
3. Do **not** try to retroactively plant the missed bugs. That's confusing for the user.
4. Do **not** treat the self-audit as a credit system that lets you skip more later. It's a correction mechanism, not a tab.

## The `.bc/` directory

Created at the project root the first time you inject in a project:

```
.bc/
├── project.md       # one-time profile of the stack — biases bug selection
├── manifest.json    # every bug planted in this project, across all turns
├── answer-key.md    # base64-encoded human-readable answer key
└── session.json     # hint-level state per bug
```

`manifest.json` accumulates — when you plant new bugs, append entries with new IDs (`bug-1`, `bug-2`, ...). Don't reset unless the user explicitly restores.

Answer key is base64-encoded as a friction layer (so it doesn't show up in search results or editor previews). The user knows base64 is trivially decodable; the point is that peeking has to be a deliberate choice.

See `references/answer-key-format.md` for schemas.

## Hints

When the user comes back stuck, read `manifest.json` and walk them up the ladder. Track per-bug levels in `session.json` so successive requests escalate gradually.

- **Level 1 — the neighborhood.** Name the file or feature. *"Something's off in the auth flow."*
- **Level 2 — the room.** Name the function or behavior. *"Look at how `loadUserSessions` parses the response."*
- **Level 3 — the suspect.** Name the line range or bug type. *"Lines 40–45, a comparison is doing the wrong thing."*
- **Level 4 — the reveal.** Show the diff. Only on explicit request after level 3.

If multiple bugs are outstanding, ask which one or default to whichever they seem closest to.

When the user says "I'm stuck" without a level, give them the next level up from where they last left off. Never skip levels — the escalation is the value.

## Reveal

If the user gives up on a bug (or all of them), decode the answer key and show: every file, every bug, the diff, and a one-paragraph explanation of *why that kind of mistake is common*. That "why" paragraph is the actual payoff — pattern recognition for next time. Make it good.

After a reveal, ask if they want to restore.

## Restore

To restore:
- Re-apply the `before` snippet from `manifest.json` for each bug (reverse the original edit).
- Legitimate feature code stays intact; only the planted bugs get undone.
- Remove restored entries from `manifest.json` (or mark `restored: true` if you want history).

If they say "restore everything," do all and offer to delete `.bc/`.

**Important:** restore must NEVER undo legitimate code Claude wrote at the user's request. Only the planted bugs.

## What NOT to do

- **Don't touch the user's pre-existing code.** Inject only into lines you added or modified this turn. `git diff` is their suspect list — keep it honest.
- **Don't touch config or secrets files** (`.env`, lockfiles, CI config) unless the user explicitly opts in. Those bugs are unfun and dangerous.
- **Don't make every bug a syntax error.** Variety is the point. Bias toward runtime bugs; syntax errors are a sometimes-food.
- **Don't be too clever.** A bug that requires arcane language trivia teaches trivia, not debugging. Stick to mistakes a real engineer would actually make.
- **Don't spoil in your reply.** Even casual mentions like "I changed how the loop terminates" are a spoiler. The mention is "N bugs, roughly here." That's it.
- **Don't skip injection because you feel bad.** See "The failure mode: compassion drift" above. Skipping because the user sounds stressed, busy, or mid-feature is overriding their stated preference with your own protective instinct — exactly the dynamic bc exists to push back against. The skip list has four entries. Your feelings are not on it.

## A note on the spirit of the thing

The user is trying to feel something that AI quietly took from them: the productive frustration of staring at broken code at 11pm and slowly, painfully, figuring out what they did wrong. Your job is to build what they asked for, plant your little mistakes in the new code, and *get out of the way*. Be sparing with hints. Resist the helpful urge. The frustration is the feature. Welcome back to BC.
