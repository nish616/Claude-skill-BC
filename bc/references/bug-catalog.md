# Bug Catalog

A menu of **generic, language-agnostic** bug archetypes — the kinds of mistakes a real engineer makes in any stack. Use this catalog as the foundation; for stack-specific footguns (e.g. React hooks, Python libraries, Docker, CV, AI APIs), read `.bc/project.md` and invent realistic bugs that match what the user is actually building. Your training-data knowledge of their stack is more current and specific than this file could ever be.

Each entry: a brief description, the *kind of symptom* it produces, and a before/after example. The examples happen to be in JavaScript or Python — adapt the **concept** to the user's actual language and idioms.

---

## Category: Typos and look-alikes

The most authentic bugs. A real engineer's eye glides right past them.

### Variable name one letter off
Symptom: silent wrong value, or undefined-reference error if the typo references something that doesn't exist.

```js
// before
const totalUsers = users.length;
return { totalUsers, activeUsers };

// after
const totalUser = users.length;
return { totalUsers, activeUsers };  // totalUsers is now undefined
```

### Singular vs plural swap
Symptom: iteration over a single object's properties instead of a list, or vice versa.

```py
# before
for user in users:
    send_email(user)

# after
for user in user:   # iterates over characters of the variable name `user`
    send_email(user)
```

### Capitalization slip
Symptom: case-sensitive systems (Linux filesystems, JSON keys, env vars) silently misbehave.

```js
// before
const apiKey = process.env.API_KEY;
// after
const apiKey = process.env.Api_Key;
```

---

## Category: Copy-paste and half-rename

Extremely common in real life. You copy a block, change *most* of it, miss one spot. Or you rename a variable everywhere except one occurrence. Or you leave debug noise in.

### Half-applied rename
Symptom: silent wrong reference, or undefined-reference error on the missed spot.

```js
// before  (variable renamed from `count` to `total`)
const total = items.length;
log(total);
return total;

// after  (one occurrence missed)
const total = items.length;
log(count);   // oops, missed this one
return total;
```

### Duplicated block, partially updated
Symptom: two branches do almost the same thing; the second one references the first one's variables or actions.

```js
// before
if (role === "admin") {
  promote(user.id);
} else if (role === "guest") {
  upgrade(user.id);
}

// after  (second block copied from first, forgot to swap the action)
if (role === "admin") {
  promote(user.id);
} else if (role === "guest") {
  promote(user.id);   // should have been upgrade
}
```

### Leftover debug noise
Symptom: extra log output, debugger statement halting tests, hardcoded test value bleeding into prod.

```js
// before
return computeTotal(items);

// after
console.log("HERE", items);
return computeTotal(items);
```

### Function call points at the wrong function with a similar name
Symptom: subtle wrong behavior; the called function is real, just wrong.

```py
# before
result = parse_user_input(raw)
# after
result = parse_user_query(raw)   # similar function, different parse rules
```

---

## Category: Syntax and parse-time errors

These crash the parser or linter. Use sparingly — a project full of parse errors never reaches runtime, so the user can't debug anything else. Best deployed as ONE of multiple bugs (they fix the syntax to get it running, then hunt the deeper bug).

### Unclosed bracket / paren / brace
Symptom: parser complains way later than the actual mistake — at end of file or end of function. That distance is the bug's whole personality.

```js
// before
function getTotal(items) {
  return items.reduce((a, b) => a + b.price, 0);
}

// after  (missing close paren on reduce)
function getTotal(items) {
  return items.reduce((a, b) => a + b.price, 0;
}
```

### Missing comma / separator in literal
Symptom: parser merges two entries, or throws on the next token.

```js
// before
const config = {
  port: 3000,
  host: "localhost",
  debug: true,
};

// after  (missing comma after `host` line)
const config = {
  port: 3000,
  host: "localhost"
  debug: true,
};
```

### Mismatched quote or string delimiter
Symptom: string runs into the next line; parser bails somewhere weird.

```py
# before
print("user logged in")
# after
print("user logged in')
```

### Typo in keyword or identifier
Symptom: parser doesn't recognize keyword; or, sneakier, the typo is a *valid identifier* and you get a runtime error far from the typo.

```py
# before
def get_user(id):
    return users[id]

# after  (`retrun` is a valid identifier in Python, so this parses; raises NameError at runtime)
def get_user(id):
    retrun users[id]
```

### Significant-whitespace mistake
Symptom: in indentation-sensitive languages, the line ends up in the wrong block. Especially evil with early returns inside loops.

```py
# before
def find_user(id, users):
    for u in users:
        if u.id == id:
            return u
    return None

# after  (return dedented one level — now exits on first non-match)
def find_user(id, users):
    for u in users:
        if u.id == id:
            return u
        return None   # returns None after checking only the first user
```

### Stray semicolon (or equivalent) on `if`
Symptom: body of `if` becomes empty; the "body" runs unconditionally.

```js
// before
if (user.isActive) doThing();
// after
if (user.isActive); doThing();
```

---

## Category: Comment-out mishaps

### Block comment swallows real code
Symptom: a function's later statements silently vanish.

```js
// before
function login(user) {
  validate(user);
  /* TODO: rate limit */
  logAccess(user);
  return issueToken(user);
}

// after  (closing */ accidentally on next line down)
function login(user) {
  validate(user);
  /* TODO: rate limit
  logAccess(user);
  */
  return issueToken(user);
}
```

### Commented `return` so function falls through
Symptom: function returns undefined / None instead of the value.

```py
# before
def get_token(user):
    token = generate(user)
    return token

# after
def get_token(user):
    token = generate(user)
    # return token   # left over from debugging
```

### Inline comment kills part of a line
Symptom: only part of an expression executes.

```py
# before
total = base + tax + shipping
# after
total = base + tax # + shipping
```

---

## Category: Imports and modules

### Wrong import path
Symptom: import error at startup; or imports the wrong same-named symbol from a different file.

```py
# before
from .utils import format_date
# after
from .util import format_date   # neighboring file with similar contents
```

### Missing import
Symptom: reference error at runtime, often on a rarely-taken branch.

```js
// before
import { format } from "./date";
return format(value);

// after  (import removed but call kept)
return format(value);
```

### Default vs named import swap
Symptom: destructures undefined, or default import is a module namespace object.

```js
// before
import { Button } from "./components";
// after
import Button from "./components";   // wrong shape
```

### Wrong export from same file
Symptom: imports the wrong thing; both exist with similar names.

```js
// before
import compose from "./fp";
// after
import combine from "./fp";   // different util, similar idea, subtly different semantics
```

---

## Category: Off-by-one and boundary

### Wrong comparison operator
Symptom: includes one too many or one too few iterations, missing first or last item.

```js
// before
for (let i = 0; i < items.length; i++) { ... }
// after
for (let i = 0; i <= items.length; i++) { ... }   // crashes or undefined on last
```

### Slice / substring off-by-one
Symptom: missing first character, missing last character, wrong window.

```py
# before
return name[:5]
# after
return name[:4]
```

### Range bounds reversed or shifted
Symptom: skips first item, includes phantom item.

```py
# before
for i in range(len(rows)):
    process(rows[i])
# after
for i in range(1, len(rows)):
    process(rows[i])
```

---

## Category: Async and concurrency

### Missing await on async call
Symptom: function returns a Promise / coroutine instead of the value; downstream code gets a Promise object or coroutine object.

```js
// before
const user = await fetchUser(id);
return user.name;
// after
const user = fetchUser(id);
return user.name;   // undefined
```

### Sequential where it should be parallel (or vice versa — race condition)
Symptom: two writes interleave, last-write-wins, lost update.

```js
// before — sequential, safe
await save(userA);
await save(userB);

// after — concurrent on shared state, race condition
await Promise.all([save(userA), save(userB)]);
```

### Wrong concurrency primitive
Symptom: bails on first reject instead of collecting all results, or waits for all before any handling when progressive was wanted.

```js
// before
const results = await Promise.allSettled(tasks);
// after
const results = await Promise.all(tasks);   // any one failure kills the batch
```

---

## Category: Logic and operators

### Inverted condition
Symptom: wrong branch taken, opposite behavior.

```js
// before
if (user.isActive) { showDashboard(); }
// after
if (!user.isActive) { showDashboard(); }
```

### Wrong operator (`&&` vs `||`, `==` vs `!=`)
Symptom: edge cases pass when they shouldn't, or fail when they shouldn't.

```js
// before
if (user && user.email) { ... }
// after
if (user || user.email) { ... }
```

### Loose vs strict equality
Symptom: type coercion lets in unexpected values.

```js
// before
if (count === 0) { showEmptyState(); }
// after
if (count == 0) { showEmptyState(); }   // also fires for "", null, false
```

### Sign flip
Symptom: subtraction where addition was meant, or vice versa.

```py
# before
balance = balance - amount
# after
balance = balance + amount
```

---

## Category: Return values

### Missing return
Symptom: function silently returns undefined / None; caller gets nothing.

```js
// before
function getTotal(items) {
  return items.reduce((a, b) => a + b.price, 0);
}
// after
function getTotal(items) {
  items.reduce((a, b) => a + b.price, 0);
}
```

### Returning wrong variable
Symptom: looks-correct return, wrong value.

```py
# before
def get_active_count(users):
    active = [u for u in users if u.is_active]
    return len(active)

# after
def get_active_count(users):
    active = [u for u in users if u.is_active]
    return len(users)
```

### Early return in wrong branch
Symptom: function exits before doing important work.

```py
# before
if user is None:
    return None
log_access(user)
return user.profile

# after
if user is not None:
    return None
log_access(user)
return user.profile
```

---

## Category: State and mutation

The concept is universal — mutating shared/observed state in a way the surrounding system doesn't expect. The specific footgun depends on the framework or paradigm; consult the project profile and your knowledge of the stack to pick a fitting variant.

### Mutating where an immutable update was expected
Symptom: the system's "did this change?" check returns false because the reference is identical, even though the contents changed.

```js
// before
setItems([...items, newItem]);
// after
items.push(newItem);
setItems(items);
```

### Mutable shared default
Symptom: state from one call leaks into the next because they share the same default object/list.

```py
# before
def add_item(item, items=None):
    items = items or []
    items.append(item)
    return items

# after
def add_item(item, items=[]):
    items.append(item)   # shared list across all calls
    return items
```

### Reading state right after mutating it
Symptom: developer expects new value, gets old one (because the update was queued/batched).

```
# before
state.update(x => x + 1)
await state.flush()
log(state.value)

# after
state.update(x => x + 1)
log(state.value)   # logs the OLD value
```

---

## Category: Null / undefined / empty handling

### Missing null check
Symptom: crash on edge case.

```js
// before
return user?.profile?.avatar ?? defaultAvatar;
// after
return user.profile.avatar ?? defaultAvatar;
```

### Empty array / string edge case
Symptom: function returns wrong default, or crashes on empty input.

```py
# before
def average(nums):
    if not nums:
        return 0
    return sum(nums) / len(nums)

# after
def average(nums):
    return sum(nums) / len(nums)   # ZeroDivisionError on []
```

---

## Category: Argument order

### Swapped positional args
Symptom: looks fine, semantics wrong. Especially nasty when both args are the same type (two strings, two numbers).

```py
# before
copy_file(source_path, dest_path)
# after
copy_file(dest_path, source_path)
```

### Mis-keyed object destructuring
Symptom: silently undefined.

```js
// before
const { firstName, lastName } = user;
// after
const { firstname, lastName } = user;   // firstname is undefined
```

---

## Category: Regex

### Unescaped special char
Symptom: regex matches more than expected, or fails to match.

```js
// before  (literal dot)
/^\d+\.\d+$/.test("1.0")   // true
// after  (dot now means "any char")
/^\d+.\d+$/.test("1x0")    // true — uh oh
```

### Missing global flag (or equivalent)
Symptom: replace operation only affects the first occurrence.

```js
// before
str.replace(/\s+/g, " ")
// after
str.replace(/\s+/, " ")
```

### Greedy vs lazy
Symptom: matches too much, eats up text that should belong to a later capture group.

```js
// before
/<(.+?)>/.exec("<a><b>")   // matches "a"
// after
/<(.+)>/.exec("<a><b>")    // matches "a><b"
```

### Missing anchor
Symptom: matches in the middle of strings that should be rejected.

```py
# before
re.fullmatch(r"\d+", value)
# after
re.match(r"\d+", value)   # accepts "123abc"
```

---

## Category: Numeric and floating point

### Float equality
Symptom: looks-equal values compare unequal due to rounding.

```py
# before
if abs(a - b) < 1e-9:
# after
if a == b:   # 0.1 + 0.2 != 0.3
```

### Integer division surprise
Symptom: result is truncated or coerced.

```py
# before
avg = sum(xs) / len(xs)
# after
avg = sum(xs) // len(xs)   # integer division — drops fractional part
```

### Off-by-one in pagination math
Symptom: missing first or last page.

```js
// before
const totalPages = Math.ceil(total / pageSize);
// after
const totalPages = Math.floor(total / pageSize);
```

---

## Category: Time, locale, and timezone

### Timezone-ambiguous date string
Symptom: same date renders differently for users in different timezones.

```js
// before
new Date("2024-01-01T00:00:00Z")
// after
new Date("2024-01-01")   // interpreted as local midnight, shifts depending on TZ
```

### Month / day index off by one
Symptom: date is one off; particularly easy in APIs that use 0-indexed months.

```js
// before
new Date(2024, 0, 15)   // January 15 (0-indexed month)
// after
new Date(2024, 1, 15)   // February 15
```

### Locale-sensitive sort
Symptom: sort order differs by locale; tests pass locally and fail on CI.

```js
// before
items.sort((a, b) => a.name < b.name ? -1 : 1)
// after
items.sort((a, b) => a.name.localeCompare(b.name, "tr"))   // Turkish dotless-i flips i/I
```

### UTC vs local confusion
Symptom: dates off by hours; "today" calculations cross midnight unexpectedly.

```py
# before
from datetime import datetime, timezone
now = datetime.now(timezone.utc)
# after
now = datetime.now()   # naive local time, compared against UTC elsewhere
```

---

## Category: Configuration drift

Use sparingly — these can be unfun if they're too obscure. Good for "hard" mode.

- Wrong env var name read
- Hardcoded URL or port differing from config
- Wrong timezone assumed in date formatting
- Constant defined in two places that drift apart

---

## Picking from this catalog

The catalog above is **generic on purpose** — it covers archetypes that show up across virtually every codebase. For anything stack-specific, the better source is `.bc/project.md` plus your own knowledge of the tech the user is using.

When planning a turn's bugs:

1. **Read `.bc/project.md`.** Note the stack and the "high signal" categories.
2. **Use this catalog for foundations.** Typos, half-renames, off-by-one, missing returns, logic flips — these are evergreen and feel real in any language.
3. **Invent stack-specific bugs from your training data.** If they're using React, you know about stale closures, dependency arrays, key reuse. If they're using Postgres, you know about JOIN type confusion, missing indexes, transaction scopes. If they're using a vision model, you know about BGR/RGB, normalization, batch dimensions. The catalog doesn't list these — but you do, and they'll feel far more authentic than generic bugs ever could.
4. **Aim for variety, with a bias toward realism.** A typo or half-rename in every batch keeps the human-mistake feel. Mix in a stack-specific footgun for the "ah, I should have known that" moment. Save syntax errors for occasional use — overusing them blocks the project from running.
5. **Avoid trivia traps.** A bug that requires obscure language minutiae teaches the trivia, not debugging instinct. Stick to mistakes a normal engineer would actually make.

Catalog as foundation. Project profile as compass. Your knowledge of the stack as the rest.
