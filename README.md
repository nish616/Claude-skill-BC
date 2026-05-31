# BC — Before Claude

> A Claude skill for the engineer who misses being stuck.

Remember debugging your own code? Staring at a stack trace at 11pm, slowly figuring out which one of the seventeen things you changed actually broke the thing? That whole experience — the productive frustration that taught you a framework — kind of evaporated the moment AI started shipping you working code on demand.

**BC brings it back.**

When this skill is enabled, every coding turn comes with 1–2 deliberately planted, realistic human mistakes in the new code. Typos, missing `await`s, off-by-one errors, half-renamed variables, wrong import paths, copy-paste fails. The kinds of bugs you'd actually make at 2am while learning a new framework.

You then have to find them. The skill keeps an answer key. It'll give you hints when you ask, reveal when you give up, and restore the code when you're done.

There's also a **chaos mode** for when you want to practice on your existing codebase rather than waiting for the next feature you ask Claude to build. See below.

---

## How it feels in practice

```
you:    add a likes feature to the posts API

claude: built it — POST /posts/:id/likes, plus a likes count on the
        post object. BC: 2 bugs in the new handler. Run it and see
        what shows up.

you:    [tests it; the count increments by 2 instead of 1]
        wait what

you:    hint please

claude: level 1 — look at how the increment happens, not at the route

you:    [stares at it for five minutes, finds it]
        oh my god it's calling save() twice in the same handler

claude: that's one of them — there's a second bug somewhere else in
        the new code. want another hint?
```

The skill stays out of the way otherwise. You can opt out per-turn (`"clean code please"`) or turn the toggle off entirely when you actually need things to work.

---

## Install

### Option A: Claude desktop (Customize → Skills)

1. Download [`bc.skill`](./bc.skill) from this repo.
2. In your Claude app, open **Customize → Skills**.
3. Click the **`+`** button.
4. Select the downloaded `bc.skill` file.
5. Toggle the **bc** skill on.

That's it. The skill is now active across all your Claude conversations.

### Option B: Claude Code CLI (auto-discovery)

```bash
git clone https://github.com/nish616/Claude-skill.git
cp -r Claude-skill/bc ~/.claude/skills/bc
```

Restart Claude Code; the skill loads automatically. (Toggle still controllable via the UI if you have the desktop app.)

---

## How it works

When BC activates in a new project:

1. **Auto-detects the stack.** Reads `package.json`, `requirements.txt`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Gemfile`, `Dockerfile`, `docker-compose.yml`, and `README.md`. Infers languages, frameworks, deployment, AI/ML libs, databases. No interview required.
2. **Writes `.bc/project.md`** with the detected stack and which bug categories to lean on.
3. **Plants bugs in code Claude writes**, biased toward what's realistic for the stack. The skill uses a generic catalog of universal mistakes (typos, off-by-one, async, etc.) plus Claude's own knowledge of stack-specific footguns (React stale closures, Docker port-mapping mishaps, vision-model BGR/RGB swaps, ORM N+1 — whatever fits).
4. **Tracks every planted bug** in `.bc/manifest.json` so it can give hints, reveal, or restore later.

### Chaos mode (planting bugs in your existing code)

Normal mode only plants bugs in code Claude writes during a turn. Your existing code is sacred by default. Sometimes that's not what you want. Sometimes you want to practice debugging on the actual codebase you already built.

**Trigger:** say `"BC initiate chaos"`. Variants like `"BC chaos mode"` or `"plant bugs in my existing code"` also work.

**Before it fires:**

1. Your git working tree must be clean. bc will refuse otherwise. This is so you have a guaranteed restore path, and a clean diff later for spotting which lines are suspect.
2. bc will ask for scope and quantity if you didn't specify. Defaults: 3 to 5 bugs across your source directories, mixed difficulty. You can override with phrases like `"BC initiate chaos in src/auth, 7 bugs, hard mode"`.
3. bc skips test files by default (they're how you'll find the bugs), along with config, secrets, lockfiles, and generated code.

**Restoring chaos bugs:** since they're in your real code, restore is more critical. bc offers two paths and lets you pick: surgical (re-apply the `before` snippet from the manifest, preserving any other changes) or wholesale (`git checkout -- <files>`, safe because the pre-flight guaranteed a clean starting tree).

Chaos mode and normal injection coexist. Chaos plants bugs on demand in existing code; normal injection keeps planting in new code Claude writes. Same manifest, same hint ladder, same reveal.

### Opting out

- **Globally:** toggle the skill off in Customize → Skills.
- **Per-turn:** say `"clean code please"` or `"no bc on this one"` in your message.
- **Automatically:** the skill skips itself when you're debugging an existing problem (no piling bugs on bugs).
- **Note:** chaos mode never fires automatically. It requires explicit invocation.

### Hint ladder

When you're stuck, ask for a hint. The skill escalates gradually:

1. **The neighborhood** — name the file or feature area
2. **The room** — name the function or behavior
3. **The suspect** — name the line range or bug type
4. **The reveal** — show the diff

You can also say `"reveal"` to give up entirely and see every planted bug with a one-paragraph explanation of why that kind of mistake is common.

### Restoring

Say `"restore"` and the skill reverses every planted bug, leaving the legitimate feature code intact.

---

## What's in the box

```
bc-skill/
├── README.md             this file
├── LICENSE               MIT
├── bc.skill              prebuilt — drop into Customize → Skills
├── package.py            rebuild bc.skill from source
└── bc/                   the skill source
    ├── SKILL.md          the brain — workflow and rules
    └── references/
        ├── bug-catalog.md       generic bug archetypes
        └── answer-key-format.md schema for .bc/ session files
```

### Rebuilding after edits

```bash
python3 package.py bc
```

That regenerates `bc.skill`. Re-upload through Customize → Skills (`⋮` → Remove on the old one, then `+` to upload the new one).

---

## Contributing

The bug catalog is intentionally generic — universal archetypes only. Stack-specific bugs (React hooks, Docker compose, vision models, etc.) are inferred by Claude at runtime from the project profile.

PRs welcome for:
- New generic bug archetypes (must apply across multiple languages/stacks)
- Improvements to the auto-profile detection (more manifest types, better inference)
- Hint-ladder refinements
- Better restore logic

Avoid PRs that add stack-specific catalog sections — that's deliberately delegated to Claude's runtime knowledge.

---

## License

MIT — see [LICENSE](./LICENSE).

---

**A note on the spirit of the thing:** AI has quietly taken the productive frustration out of learning to code. BC isn't about being adversarial; it's about putting back a little bit of the chaos that made debugging the thing that actually taught you. Have fun with it. The frustration is the feature.
