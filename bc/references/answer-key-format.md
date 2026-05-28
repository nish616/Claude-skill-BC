# Answer Key and Session Files Format

The `.bc/` directory ("Before Claude" session state) contains four files. This document specifies each one.

---

## `project.md`

Plain markdown — written once when BC first activates in a project, refreshed when the stack meaningfully changes or the user asks. Read at the start of every bug-planting turn to bias selection toward stack-appropriate footguns.

Keep it short. The whole point is fast context — this isn't a doc for humans.

### Template

```markdown
# Project profile

## What this is
One or two sentences describing the project and what it does.

## Stack
- Language(s): ...
- Framework(s): ...
- Storage / data: ...
- Deployment: ...
- AI / ML (if any): ...
- External integrations: ...

## Active surfaces
- Bullet list of the modules, services, or layers where bugs will be relevant.

## Bug categories to bias toward
- High signal (in the stack): name the stack-specific footguns to lean on —
  e.g. "framework's hook semantics," "container networking," "ORM N+1,"
  "vision-model preprocessing," "library X's chained-assignment gotcha,"
  etc. Be specific to what they're actually using.
- Low signal (skip — not in the stack): name the categories that would feel
  out of place — e.g. "React" for a Rust CLI, "SQL" for a static site, etc.

## Notes from the user
- Anything they mentioned: WIP areas, things they're learning, things they
  want bugs in or out of.
```

### How to fill it in

The generic bug-catalog covers archetypes that work in any codebase. For stack-specific bugs (React hook gotchas, Docker compose footguns, vision-model preprocessing mistakes, ORM N+1, JVM classpath issues, etc.) the answer isn't to enumerate them in the catalog — it's to read the user's stack and use your training-data knowledge of that stack to invent the kinds of bugs a real engineer makes when learning it.

When picking bugs for a turn, prioritize "high signal" categories from this file. Skip "low signal" ones — they'd feel artificial.

---

## `manifest.json`

Machine-readable record of every injected bug. This is what you read when the user asks for a hint, and what you use to restore. Plain JSON — not encoded.

```json
{
  "version": 1,
  "created_at": "2026-05-23T14:00:00Z",
  "difficulty": "medium",
  "framework_hints": ["react", "typescript"],
  "bugs": [
    {
      "id": "bug-1",
      "file": "src/components/UserList.tsx",
      "approximate_line": 42,
      "category": "react-hooks",
      "subcategory": "stale-dependency-array",
      "description_internal": "Removed `userId` from useEffect deps; effect won't re-run when prop changes.",
      "before": "  useEffect(() => { fetchUser(userId); }, [userId]);",
      "after":  "  useEffect(() => { fetchUser(userId); }, []);",
      "behavior_hint": "Switching between users keeps showing the first user's data.",
      "hints": {
        "level_1": "Something's off in how the user list reacts to selection changes.",
        "level_2": "Look at the effect that fetches user data when a user is selected.",
        "level_3": "The dependency array on the useEffect at the top of UserList.tsx is wrong."
      }
    }
  ]
}
```

Field notes:
- `approximate_line` is a hint, not authoritative — the file may shift. Always find the bug by searching for the `after` snippet.
- `description_internal` is *your* note to yourself. Never show this to the user verbatim — derive hints from it.
- `behavior_hint` informs `brief.md` and answers the user's "what should I be seeing?" question.
- `hints.level_*` are pre-written but you can improvise based on what the user has tried.

---

## `answer-key.md` (base64-encoded)

Human-readable answer key, but base64-encoded as a friction layer to prevent accidental peeks. The file contains a single base64 blob with this header so future-you knows what it is:

```
# BC answer key — DO NOT PEEK
# decode with: base64 -d < answer-key.md
# (or just ask the skill to reveal)

<base64 blob here>
```

The decoded content is a markdown document like this:

```markdown
# Answer Key

## Bug 1 — `src/components/UserList.tsx:42` (react-hooks, stale-dependency-array)

**What was changed**

  - useEffect(() => { fetchUser(userId); }, [userId]);
  + useEffect(() => { fetchUser(userId); }, []);

**Why this is a common mistake**

The empty dependency array is a frequent footgun: it looks like "run once on mount,"
which is sometimes what you want, but here the component needs to re-run the effect
whenever `userId` changes. The closure captures the initial `userId` and never updates.

The React team's eslint-plugin-react-hooks would flag this, which is part of why it's
worth getting in the habit of trusting that warning.
```

Repeat for each bug. The "why this is common" paragraph is the *learning payoff* — the user reads the whole key after solving (or giving up) and walks away with pattern recognition for next time. Take a beat to make it good.

To produce the encoded file:

```bash
base64 < /tmp/decoded-answer-key.md > .bc/answer-key.md
# (and prepend the header lines manually or via cat)
```

---

## `brief.md` (plain text, the user reads this)

The briefing the user reads. Plain markdown, no spoilers.

```markdown
# BC — Before Claude

**Difficulty:** medium
**Bugs injected:** 3
**Files touched:** see below, but you'll find out which ones

## What to look for

When you run the app, you'll notice:
- Selecting different users sometimes shows stale data
- One of the totals on the dashboard is off by one

That's roughly where the bugs live. The rest is up to you.

## When you're stuck

- Ask Claude for a hint. Hints come in escalating levels (vague → specific → diff).
- Ask Claude to reveal everything when you give up.
- Ask Claude to restore the original code when you're done.

Good luck. Try to resist the urge to peek.
```

Tips for writing a good brief:
- Be specific enough that the user has somewhere to start. "Something's broken somewhere" is unfun.
- Be vague enough that you haven't pointed at the bug. If you mention "the dashboard's total is off," don't also mention "the calculation in `computeTotal`."
- For higher difficulties, you can omit symptom hints entirely and just say "run the tests and see what fails."

---

## `session.json`

Tracks session state, primarily for hint escalation.

```json
{
  "started_at": "2026-05-23T14:00:00Z",
  "difficulty": "medium",
  "total_bugs": 3,
  "hint_levels": {
    "bug-1": 0,
    "bug-2": 0,
    "bug-3": 0
  },
  "found_bugs": [],
  "revealed": false
}
```

- Increment `hint_levels[bug-id]` each time you give a hint for that bug.
- When the user says "I fixed it" or "I found this bug," add the bug id to `found_bugs` (you may need to ask them which one, or infer from what they describe).
- Set `revealed: true` once the full reveal has been shown.

---

## Cleanup

When restoring:
1. Reverse every bug using `before`/`after` from `manifest.json` (or `git checkout` the touched files if the repo state allows).
2. Delete the entire `.bc/` directory.
3. Confirm to the user the project is back to its pre-injection state.
