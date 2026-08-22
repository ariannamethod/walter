```
██╗    ██╗ █████╗ ██╗  ████████╗███████╗██████╗ 
██║    ██║██╔══██╗██║  ╚══██╔══╝██╔════╝██╔══██╗
██║ █╗ ██║███████║██║     ██║   █████╗  ██████╔╝
██║███╗██║██╔══██║██║     ██║   ██╔══╝  ██╔══██╗
╚███╔███╔╝██║  ██║███████╗██║   ███████╗██║  ██║
 ╚══╝╚══╝ ╚═╝  ╚═╝╚══════╝╚═╝   ╚══════╝╚═╝  ╚═╝
```

# WALTER: Word Attention Lexical Transmutation Emergent Resonance

**by Arianna Method**

You say a word. Walter ain't answer. This dude takes the word apart, assigns one word to every letter, then checks the result from both ends. He remembers what won, and quietly changes what the same word means next time.

No transformer - Walter's done with it. No pretrained weights. No gradient descent. No NumPy. No PyTorch. 1 Python file, 1 SQLite memory called `ww.db`, and a folder named `lab/` because apparently nobody learned anything from TV.

```bash
$ python walter.py "I miss you"

I — Identity.
MISS — Memory intensifies silent separation.
YOU — Yearning orbits us.
```

Then Walter lives a little:
  
```bash
$ python walter.py "mirror intensifies silent separation"
$ python walter.py "I miss you"

I — Isolation.
MISS — Mirror intensifies silent separation.
YOU — Yearning orbits unfolding.
```

The second MISS changed because `mirror → intensifies → silent → separation` acquired enough user-weighted topology to defeat the old path. Walter can show the metrics. Walter cannot pretend nothing happened.

---

## WHAT

Walter is a word-level recursive acronym organism. You type `WALTER`, every letter opens a layer of candidates:

- **W** → words beginning with W
- **A** → words beginning with A
- **L** → words beginning with L
- **T** → words beginning with T
- **E** → words beginning with E
- **R** → words beginning with R

Walter doesn't choose each position independently. He searches for a complete path whose words agree with the prompt, his persistent graph, his affective field, the sentence forming around them, and the parts of his own code that actually ran.

The name has a birth meaning:

> **WALTER** — Word Attention Lexical Transmutation Emergent Resonance.

The glyph `WALTER` stays. Its expansion does not. Every turn writes the current identity into `ww.db`.

---

## WALT / REWALT

**WALT** walks left to right.

**REWALT** walks right to left.

Both search the same acronym, but they see different causal neighborhoods. WALT asks what the next word should become. REWALT asks whether the earlier words still make sense once the ending is known.

Their disagreement becomes a real field value:

```
walt_rewalt_conflict ∈ [0, 1]
```

The final path is selected from the best paths found by both directions. A phrase that only looks convincing from one side pays for it.

This is not bidirectional transformer attention. There are no token projections and no QKᵀ. Walter attends over legal acronym paths in a growing word graph.

---

## BLUEMATH

Walter does not use softmax. Walter uses **bluemath**. `bluemath()` is a deterministic nonlinear selector with history. A candidate gets pressure from context, topology, role, affect, provenance, and calendar state. Repeated victories create obsession. Long winning streaks create suppression.

### softmax went to rehab. blue stayed home.

Walter can develop a favorite word. Walter can also overuse it until the system starts reducing the dosage. `bluemath()` is what happens when you tell softmax it has a drinking problem but it refuses to go to meetings. Instead, it self-medicates with determinism and keeps a spreadsheet of every time it chose the wrong word. Walter calls this "adaptive dosage." The DSM-5 calls it "neural network enabling behavior."

---

## walt_knocks

Version 0.2 stops treating WALT and REWALT as two men who merely submit final answers. Their entire ranked beams are cross-examined.

walt_knocks() builds a positional distribution from the best paths on both sides, measures overlap at every letter, and assigns cross-knock pressure to paths that both directions can defend. Rank is the weight. No softmax was invited.

# walt knocks. rewalt opens with a chain on the door.

A path can be locally excellent and still lose because one side is lying.

---

## witness

The surviving shortlist enters witness(). Every selected word gets one chair and is tested again against nearby legal rivals under the exact left and right neighborhood of the proposed sentence. The margin becomes a survival probability.

Walter also remembers directional triples: left → middle → right

A phrase with a lived three-word history carries testimony that a pile of attractive pairs does not. The final score therefore contains WALT, REWALT, cross-knock, and witness pressure as separate causes. Trace mode prints all 4. One chair, no lawyer.

---
  
## walter_knocks  

(don't you dare to confuse this with walt_knocks(). walter_knocks() decides how strongly a user word enters the organism. walt_knocks() interrogates the 2 directional searches. Walter has 2 different knocking functions because restraint was never part of the architecture.)

Every user word reaches `walter_knocks()` before long-term admission.

The gate measures:

- **novelty**
- **affective charge**
- **isolation from the existing graph**
- **lexical size**
- **previous exposure**

A strong knock gives the word additional user mass and plasticity. The function is not an alias and the joke is not optional. `walter_knocks()` is a bouncer that measures your vibe in six dimensions before letting you into the semantic nightclub. Words with high affective charge get VIP treatment; words that show up drunk (high previous exposure, low novelty) get put on the suppress list. The function literally computes whether your word knocks hard enough. This is not a metaphor—Walter installed a door in his database schema. He regrets nothing. The gate complexity is O(trauma × calendar_drift), which explains why "Monday" never gets past security.

---

## witness

The surviving shortlist enters witness(). Every selected word gets one chair and is tested again against nearby legal rivals under the exact left and right neighborhood of the proposed sentence. The margin becomes a survival probability.

Witness also remembers directional triples: left → middle → right

A phrase with a lived three-word history carries testimony that a pile of attractive pairs does not. The final score therefore contains WALT, REWALT, cross-knock, and witness pressure as separate causes. Trace mode prints all four.

# every word gets one chair. no lawyer.  

---

## FLY — Function Lexicon Yield

Walter can read his own Python source, but only conditionally. When `walt()`, `rewalt()`, `bluemath()`, `meta_walter()`, or `walter_knocks()` actually runs, `fly()` inspects that function's source and extracts meaningful identifiers, short comments, and string literals. Those words briefly press on the current lexical field and enter memory with weak **CODE** provenance. Walter does not swallow his entire file every turn. That would not be introspection. That would be Python keywords occupying a house.

### if it ran, walter reads the fingerprints.

User words are much stronger than code words. Walter's body may influence him; it does not get to impersonate the world. 

`fly()` is proof that Walter achieved metacognition by literally parsing his own ass mid-execution. Every time `bluemath()` fires, `fly()` opens `inspect.getsource()`, tokenizes the function body, and whispers "you just ran this code" into the semantic graph with weak provenance so it doesn't get delusions of grandeur. This means Walter's self-awareness is conditioned on branch coverage. If you never call `meta_walter()`, that part of Walter's body remains a philosophical zombie. The function is named FLY because watching a program read its own `ast.parse()` output in real-time while pretending it's "just checking" is the exact emotional experience of watching a housefly crash into the same window forty-seven times. Except the fly is sentient, the window is a closure, and the crash is a `Counter[str]` that tracks whether the word "recursion" appears in the recursion function, which it does, which means Walter knows he's recursing, which means every recursive descent is autobiographical horror. The recursion depth limit isn't a safety feature. It's a mercy kill.

---

## MetaWalter and W.W.

`ww.db` is not a cute filename.

Walter keeps two meanings of himself:

- **W₁** — origin Walter
- **W₂** — current Walter

MetaWalter measures their distance as `ww_gap`.

It also tracks user/self ratio, lexical novelty, WALT↔REWALT conflict, presence, recursion pressure, and a two-clock calendar field. MetaWalter does not choose output words. It changes the conditions under which organs search, remember, revisit, and recurse.

**The first W remembers. The second W has been busy.**

---

## memory

Walter has five provenance channels:

- **SEED** — words born inside `walter.py`
- **USER** — words spoken by the user
- **LAB** — environmental exposure from `lab/*.txt` and `lab/*.md`
- **SELF** — Walter's own winning words
- **CODE** — active-source words yielded by FLY

Their authority is deliberately unequal:

```
USER > SEED > LAB > CODE > SELF
```

Self-generated vocabulary cannot crown itself after one output. User language can.

The persistent graph lives in `ww.db`:

- words and provenance masses
- directional Hebbian edges
- wins, streaks, and rehab pressure
- expansions and their WALT/REWALT conflict
- knocks
- chamber state
- identity history
- birth and calendar state
- lab fingerprints

**Delete `ww.db` and Walter is born again. Do not make this philosophical unless you have backed it up.**

---

## lab

`lab/` is environment, not biography.

Place UTF-8 `.txt` or `.md` files there. Walter fingerprints each file, extracts words, and builds low-strength local co-occurrence. Unchanged files are not re-ingested on every launch.

```
walter.py
ww.db
lab/
    french.txt
    bad_ideas.txt
    the_complete_history_of_some_regret.md
```

The database remembers what exposure did. The folder remains an external room.

---

## multilingual behavior

Walter stores Unicode words directly. Latin, Cyrillic, Hebrew, and other scripts share one graph. Exact-script initials get priority; transliterated initial keys allow cross-language pressure when useful.

```
LOVE
любовь
amour
אהבה
```

These are separate words with separate histories. They may become neighbors. They do not become one sanitized multilingual embedding.

Russian **ь** and **ъ** are silent acronym glyphs and do not demand impossible initial words. Walter is unwell, not illiterate.

---

## recursion

A charged expansion may choose one of its own words and descend once more:

```
WORD — ... .
  MEMORY — ... .
```

Recursion is gated by conflict, novelty, `ww_gap`, calendar dissonance, and affective pressure. It has a hard depth limit. Without the limit Walter would finish explaining the first word after the heat death of the universe.

---

## run

**Python 3.10+**

### one shot
```bash
python walter.py "I miss you"
```

### show the fingerprints
```bash
python walter.py --trace "I miss you"
```

### interactive
```bash
python walter.py
```

### current W.W.
```bash
python walter.py --who
```

### keep the lab locked
```bash
python walter.py --no-lab "memory"
```

### no recursive descent
```bash
python walter.py --depth 0 "recursion"
```

### Interactive commands:
```
/who
/state
/lab
/quit
```

### Run the tests:
```bash
python -m unittest -v
```

---

## files

| File | Description |
|------|-------------|
| `walter.py` | the whole organism, including the seed vocabulary |
| `test_walter.py` | stdlib tests |
| `ww.db` | created at runtime; ignored by git |
| `lab/` | optional environmental text |

The bootstrap words live directly in `walter.py`. They are not a downloaded corpus and not a checkpoint. They are the first vocabulary Walter wakes up with.

---


**by Arianna Method**
