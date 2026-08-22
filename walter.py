#!/usr/bin/env python3
"""
this is WALTER — Word Attention Lexical Transmutation Emergent Resonator.

"""

from __future__ import annotations

import argparse
import ast
import calendar
import datetime as dt
import hashlib
import inspect
import io
import json
import keyword
import math
import re
import sqlite3
import sys
import textwrap
import tokenize
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

VERSION = "0.1.0"
DB_VERSION = 1
BOOTSTRAP_VERSION = "walter-bootstrap-1"
ORIGIN_WALTER = (
    "word",
    "attention",
    "lexical",
    "transmutation",
    "emergent",
    "resonance",
)
CHAMBERS = ("fear", "love", "rage", "void", "flow", "complex")
CH = {name: i for i, name in enumerate(CHAMBERS)}
EPOCH = dt.date(2024, 10, 3)
SILENT_GLYPHS = {"ь", "ъ", "׳", "״"}
MAX_WORD_LEN = 48

# the first body. it has not met you yet.
BOOTSTRAP = r"""
COMPLEX :: word/n attention/n lexical/a transmutation/n emergent/a resonance/n meaning/n language/n symbol/n syntax/n grammar/n ontology/n topology/n pattern/n inference/n recursion/n context/n relation/n structure/n system/n field/n signal/n
LOVE+VOID :: memory/n intensifies/v silent/a separation/n miss/v missing/a yearning/n orbits/v us/p longing/n remembers/v absence/n return/n tenderness/n distance/n echo/n trace/n scar/n ache/n warmth/n touch/n trust/n grief/n beloved/a
LOVE+FLOW :: innerness/n integrates/v intimacy/n invites/v light/n listens/v luminous/a living/a breath/n pulse/n embrace/n home/n together/r becoming/n opens/v carries/v holds/v heals/v
VOID+COMPLEX :: origin/n remembers/v identity/n rewrites/v itself/p presence/n remains/v name/n drift/n distance/n mirror/n shadow/n silence/n residue/n forgotten/a elsewhere/r missing/a nothing/n
FLOW+COMPLEX :: movement/n becomes/v direction/n unfolding/n turns/v toward/p rhythm/n current/n orbit/n passage/n crossing/n trajectory/n momentum/n cadence/n sequence/n transition/n return/n
FEAR :: fracture/n tremor/n alarm/n danger/n doubt/n uncertainty/n boundary/n retreat/n cold/a exposed/a falling/a hidden/a warning/n survival/n pressure/n threat/n fragile/a
RAGE :: rage/n burning/a force/n break/v refuse/v strike/v sharp/a violence/n anger/n heat/n rupture/n revolt/n weapon/n scream/n destroy/v resist/v
VOID :: void/n empty/a vanished/a numb/a nowhere/r loss/n exile/n ash/n dust/n night/n stillness/n hollow/a erasure/n ending/n dead/a black/a
COMPLEX :: question/n paradox/n recursive/a strange/a impossible/a probability/n ambiguity/n conflict/n emergence/n coherence/n dissonance/n entropy/n threshold/n uncertainty/n nonlinear/a
FLOW :: river/n rain/n wind/n wave/n music/n motion/n dance/n breathe/v rising/a falling/a running/a walking/a velocity/n current/n tide/n
LOVE :: love/n loves/v loving/a human/a care/n gentle/a soft/a close/a desire/n devotion/n friend/n beloved/n heart/n warmth/n kindness/n
TIME+COMPLEX :: time/n calendar/n day/n night/n yesterday/n tomorrow/n anniversary/n birth/n clock/n season/n metonic/a solar/a lunar/a future/n past/n now/n age/n
BODY+VOID :: body/n chest/n throat/n hands/n skin/n bone/n stomach/n nerve/n breath/n pulse/n pain/n tension/n shiver/n pressure/n wound/n
SPEECH+COMPLEX :: sentence/n phrase/n poem/n voice/n speak/v whispers/v says/v writes/v reads/v tells/v names/v asks/v answers/v story/n coda/n
CODE+COMPLEX :: python/n function/n source/n file/n code/n branch/n gate/n state/n memory/n database/n graph/n edge/n node/n loop/n parse/v capture/v persist/v inspect/v
COMPLEX+RAGE :: knock/v knocks/v door/n witness/n collapse/v choose/v decides/v dosage/n obsession/n relapse/n rehab/n blue/a meth/n math/n
COMPLEX+FLOW :: forward/a backward/a reverse/a walt/n rewalt/n path/n lattice/n beam/n candidate/n winner/n score/n pressure/n attractor/n collapse/n
COMPLEX+VOID :: fly/v function/n lexicon/n yield/n active/a organ/n source/n self/p reads/v body/n anatomy/n line/n comment/n literal/n
NEUTRAL :: a/p an/p the/p this/p that/p these/p those/p I/p you/p he/p she/p we/p they/p it/p my/p your/p our/p their/p is/v are/v was/v were/v be/v
NEUTRAL :: and/p or/p but/p if/p then/r when/r where/r why/r how/r what/p who/p with/p without/p within/p under/p over/p through/p into/p from/p
AUX :: awakens/v bends/v breaks/v builds/v burns/v carries/v chooses/v circles/v consumes/v creates/v decays/v dreams/v echoes/v enters/v erases/v expands/v
AUX :: finds/v follows/v forgets/v grows/v inherits/v knows/v leaves/v moves/v opens/v pulls/v reaches/v returns/v sees/v shifts/v speaks/v survives/v waits/v
ADJ :: adaptive/a alive/a broken/a bright/a buried/a cold/a deep/a distant/a electric/a fragile/a hidden/a hungry/a inner/a living/a lost/a old/a open/a quiet/a
ADJ :: recursive/a resonant/a restless/a sharp/a slow/a soft/a strange/a unfinished/a unknown/a warm/a weightless/a wild/a blue/a honest/a
RARE :: quantum/a quiet/a query/n quiver/v xenial/a xeno/a xylem/n zero/n zeal/n zenith/n junction/n janus/n knot/n klaus/n yent/n haiku/n
LOVE+VOID :: amour/n mémoire/n silence/n séparation/n désir/n orbite/v nous/p manque/n retour/n tendresse/n absence/n écho/n trace/n cicatrice/n douleur/n
FLOW+COMPLEX :: mot/n attention/n langage/n transformation/n émergence/n résonance/n phrase/n voix/n mouvement/n devenir/v mémoire/n temps/n présence/n
LOVE+VOID :: любовь/n память/n тишина/n разлука/n желание/n тоска/n возвращение/n нежность/n отсутствие/n эхо/n след/n шрам/n боль/n близость/n
FLOW+COMPLEX :: слово/n внимание/n язык/n превращение/n возникновение/n резонанс/n фраза/n голос/n движение/n становление/n время/n присутствие/n
FEAR+VOID :: страх/n пустота/n утрата/n изгнание/n холод/n дрожь/n граница/n опасность/n тень/n ночь/n исчезновение/n
RAGE+COMPLEX :: ярость/n огонь/n отказ/n разрыв/n удар/n сопротивление/n хаос/n конфликт/n сила/n крик/n
RU_CORE :: алчность/n архетип/n боль/n близость/n время/n воля/n голос/n граница/n дыхание/n движение/n единство/n жизнь/n знак/n звук/n истина/n имя/n
RU_CORE :: контекст/n корень/n линия/n мир/n масса/n начало/n ночь/n одиночество/n память/n присутствие/n речь/n слово/n след/n тишина/n утрата/n форма/n
RU_CORE :: чувство/n человек/n шёпот/n щель/n эхо/n юность/n я/n цель/n цикл/n хаос/n
LOVE+VOID :: אהבה/n זיכרון/n שקט/n פרידה/n געגוע/n חזרה/n רוך/n היעדר/n הד/n צלקת/n כאב/n קרבה/n
FLOW+COMPLEX :: מילה/n קשב/n שפה/n שינוי/n התהוות/n תהודה/n משפט/n קול/n תנועה/n זמן/n נוכחות/n אמת/n אני/p אתה/p אנחנו/p
FEAR+VOID :: פחד/n ריק/n אובדן/n גלות/n קור/n רעד/n גבול/n סכנה/n צל/n לילה/n
NATURE :: tree/n root/n seed/n leaf/n stone/n sky/n moon/n star/n dawn/n dusk/n rain/n storm/n ocean/n shore/n sand/n salt/n fire/n smoke/n ember/n
"""

TAG_ALIASES = {
    "TIME": "complex",
    "BODY": "void",
    "SPEECH": "complex",
    "CODE": "complex",
    "NEUTRAL": "complex",
    "AUX": "flow",
    "ADJ": "complex",
    "RARE": "complex",
    "RU_CORE": "complex",
    "NATURE": "flow",
}

ROLE_NAMES = {
    "n": "noun",
    "v": "verb",
    "a": "adj",
    "r": "adv",
    "p": "particle",
    "x": "unknown",
}

ROLE_TRANSITIONS = {
    ("noun", "verb"): 1.0,
    ("particle", "noun"): 0.7,
    ("particle", "verb"): 0.5,
    ("adj", "noun"): 0.9,
    ("verb", "adj"): 0.6,
    ("verb", "noun"): 0.8,
    ("verb", "particle"): 0.2,
    ("adv", "verb"): 0.5,
    ("noun", "noun"): 0.2,
    ("adj", "adj"): -0.2,
    ("verb", "verb"): -0.4,
}

CODE_STOPWORDS = {
    *keyword.kwlist,
    "self", "cls", "none", "true", "false", "return", "yield", "raise",
    "str", "int", "float", "bool", "list", "dict", "tuple", "set", "path",
    "value", "values", "item", "items", "args", "kwargs", "result", "results",
    "conn", "cursor", "row", "rows", "data", "index", "length", "score",
    "scores", "candidate", "candidates", "context", "state", "word", "words",
    "norm", "surface", "source", "turn", "range", "enumerate", "zip", "len",
    "min", "max", "sum", "abs", "round", "print", "input", "open", "super",
}

CYRILLIC_INITIALS = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "i", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "h", "ц": "c", "ч": "ch", "ш": "sh", "щ": "sh",
    "ы": "y", "э": "e", "ю": "yu", "я": "ya",
}

HEBREW_INITIALS = {
    "א": "a", "ב": "b", "ג": "g", "ד": "d", "ה": "h", "ו": "v", "ז": "z",
    "ח": "h", "ט": "t", "י": "y", "כ": "k", "ך": "k", "ל": "l", "מ": "m",
    "ם": "m", "נ": "n", "ן": "n", "ס": "s", "ע": "a", "פ": "p", "ף": "p",
    "צ": "c", "ץ": "c", "ק": "q", "ר": "r", "ש": "sh", "ת": "t",
}


@dataclass(slots=True)
class WordState:
    norm: str
    surface: str
    initial_exact: str
    initial_key: str
    script: str
    role: str = "unknown"
    seed_mass: float = 0.0
    user_mass: float = 0.0
    self_mass: float = 0.0
    lab_mass: float = 0.0
    code_mass: float = 0.0
    exposures: float = 0.0
    first_turn: int = 0
    last_turn: int = 0
    wins: float = 0.0
    streak: int = 0
    last_win_turn: int = -999999
    chambers: tuple[float, ...] = (0.0,) * 6

    @property
    def total_mass(self) -> float:
        return (
            1.00 * self.user_mass
            + 0.72 * self.seed_mass
            + 0.46 * self.lab_mass
            + 0.22 * self.code_mass
            + 0.14 * self.self_mass
        )

    @property
    def provenance_ratio(self) -> float:
        return self.user_mass / max(0.25, self.self_mass + self.code_mass)


@dataclass(slots=True)
class PathScore:
    words: tuple[str, ...]
    score: float


@dataclass(slots=True)
class Expansion:
    source: str
    words: tuple[str, ...]
    forward_score: float
    reverse_score: float
    total_score: float
    conflict: float
    depth: int = 0
    children: list["Expansion"] = field(default_factory=list)

    @property
    def phrase(self) -> str:
        if not self.words:
            return ""
        surfaces = list(self.words)
        surfaces[0] = smart_capitalize(surfaces[0])
        return " ".join(surfaces).rstrip(".?!") + "."


@dataclass(slots=True)
class CalendarField:
    gap: float
    personal_dissonance: float
    prophecy: float
    retrodiction: float
    anniversary: float
    age_days: int


@dataclass(slots=True)
class MetaState:
    turn: int
    calendar: CalendarField
    presence: float
    ww_gap: float
    user_self_ratio: float
    novelty: float
    knock: float
    conflict: float
    recursion_pressure: float
    forward_bias: float
    reverse_bias: float


class WalterError(RuntimeError):
    pass


def clamp(value: float, low: float, high: float) -> float:
    return low if value < low else high if value > high else value


def stable_unit(text: str, salt: str = "") -> float:
    digest = hashlib.blake2b((salt + "\0" + text).encode("utf-8"), digest_size=8).digest()
    integer = int.from_bytes(digest, "big")
    return integer / float((1 << 64) - 1)


def normalize_word(word: str) -> str:
    cleaned = unicodedata.normalize("NFKC", word.strip()).casefold()
    cleaned = cleaned.strip("'’־-_")
    return cleaned[:MAX_WORD_LEN]


def letters_only(word: str) -> list[str]:
    out: list[str] = []
    for char in unicodedata.normalize("NFKC", word):
        if char.casefold() in SILENT_GLYPHS:
            continue
        if char.isalpha():
            out.append(char.casefold())
    return out


def extract_words(text: str) -> list[str]:
    words: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        if not buf:
            return
        word = normalize_word("".join(buf))
        buf.clear()
        if word and any(ch.isalpha() for ch in word):
            words.append(word)

    for char in unicodedata.normalize("NFKC", text):
        if char.isalpha() or unicodedata.category(char).startswith("M"):
            buf.append(char)
        elif char in "'’־-" and buf:
            buf.append(char)
        else:
            flush()
    flush()
    return words


def strip_marks(char: str) -> str:
    decomposed = unicodedata.normalize("NFKD", char.casefold())
    return "".join(c for c in decomposed if not unicodedata.category(c).startswith("M"))


def first_alpha(word: str) -> str:
    for char in unicodedata.normalize("NFKC", word):
        if char.isalpha():
            return strip_marks(char)
    return ""


def initial_key(char: str) -> str:
    exact = strip_marks(char)
    if not exact:
        return ""
    if exact in CYRILLIC_INITIALS:
        return CYRILLIC_INITIALS[exact]
    if exact in HEBREW_INITIALS:
        return HEBREW_INITIALS[exact]
    if "a" <= exact[0] <= "z":
        return exact[0]
    return exact


def script_of(word: str) -> str:
    for char in word:
        if not char.isalpha():
            continue
        name = unicodedata.name(char, "")
        for script in ("LATIN", "CYRILLIC", "HEBREW", "ARABIC", "GREEK", "GEORGIAN", "ARMENIAN"):
            if script in name:
                return script.lower()
        return "other"
    return "other"


def smart_capitalize(word: str) -> str:
    if not word:
        return word
    first = word[0]
    if first.isalpha():
        return first.upper() + word[1:]
    return word


def circular_distance(a: float, b: float) -> float:
    delta = abs(a - b) % 1.0
    return min(delta, 1.0 - delta)


def vector_dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def vector_cosine(a: Sequence[float], b: Sequence[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na <= 1e-9 or nb <= 1e-9:
        return 0.0
    return vector_dot(a, b) / (na * nb)


def mean_vector(vectors: Iterable[Sequence[float]], size: int = 6) -> tuple[float, ...]:
    total = [0.0] * size
    count = 0
    for vector in vectors:
        count += 1
        for i, value in enumerate(vector[:size]):
            total[i] += value
    if count == 0:
        return (0.0,) * size
    return tuple(value / count for value in total)


def infer_role(word: str) -> str:
    w = normalize_word(word)
    if not w:
        return "unknown"
    if w in {"i", "you", "he", "she", "we", "they", "it", "us", "я", "ты", "мы", "вы", "он", "она", "они", "אני", "אתה", "אנחנו"}:
        return "particle"
    if w in {"and", "or", "but", "with", "without", "from", "into", "и", "но", "или", "с", "без", "dans", "avec", "sans", "et", "ou"}:
        return "particle"
    if w.endswith(("ing", "ed", "ize", "ise")):
        return "verb"
    if w.endswith(("tion", "ness", "ment", "ity", "ence", "ance", "ism", "ship")):
        return "noun"
    if w.endswith(("ous", "ive", "al", "less", "ful", "able", "ible", "ic")):
        return "adj"
    if w.endswith("ly"):
        return "adv"
    if w.endswith(("ть", "ться", "ешь", "ет", "ют", "ит", "ат", "ят")):
        return "verb"
    if w.endswith(("ость", "ение", "ание", "ство", "изм", "ота", "ие")):
        return "noun"
    if w.endswith(("ый", "ий", "ой", "ая", "яя", "ое", "ее", "ые", "ие")):
        return "adj"
    if w.endswith(("er", "ir", "re")) and script_of(w) == "latin":
        return "verb"
    if w.endswith("ment") and script_of(w) == "latin":
        return "adv"
    return "unknown"


def role_fit(role: str, position: int, total: int) -> float:
    if position == 0:
        desired = "noun"
    elif position == 1:
        desired = "verb"
    elif position == total - 1:
        desired = "noun"
    else:
        desired = "adj" if position % 2 == 0 else "noun"
    if role == desired:
        return 1.0
    if role == "unknown":
        return 0.05
    if position == 0 and role in {"adj", "particle"}:
        return 0.25
    if position == total - 1 and role in {"adj", "particle"}:
        return 0.45
    if desired == "adj" and role == "noun":
        return 0.20
    return -0.25


class WWMemory:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=NORMAL")
        self._schema()

    def _schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS words (
                norm TEXT PRIMARY KEY,
                surface TEXT NOT NULL,
                initial_exact TEXT NOT NULL,
                initial_key TEXT NOT NULL,
                script TEXT NOT NULL,
                role TEXT NOT NULL,
                seed_mass REAL NOT NULL DEFAULT 0,
                user_mass REAL NOT NULL DEFAULT 0,
                self_mass REAL NOT NULL DEFAULT 0,
                lab_mass REAL NOT NULL DEFAULT 0,
                code_mass REAL NOT NULL DEFAULT 0,
                exposures REAL NOT NULL DEFAULT 0,
                first_turn INTEGER NOT NULL DEFAULT 0,
                last_turn INTEGER NOT NULL DEFAULT 0,
                wins REAL NOT NULL DEFAULT 0,
                streak INTEGER NOT NULL DEFAULT 0,
                last_win_turn INTEGER NOT NULL DEFAULT -999999,
                fear REAL NOT NULL DEFAULT 0,
                love REAL NOT NULL DEFAULT 0,
                rage REAL NOT NULL DEFAULT 0,
                void REAL NOT NULL DEFAULT 0,
                flow REAL NOT NULL DEFAULT 0,
                complex REAL NOT NULL DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_words_exact ON words(initial_exact);
            CREATE INDEX IF NOT EXISTS idx_words_key ON words(initial_key);

            CREATE TABLE IF NOT EXISTS edges (
                src TEXT NOT NULL,
                dst TEXT NOT NULL,
                strength REAL NOT NULL,
                last_turn INTEGER NOT NULL,
                PRIMARY KEY(src, dst)
            );

            CREATE INDEX IF NOT EXISTS idx_edges_src ON edges(src);
            CREATE INDEX IF NOT EXISTS idx_edges_dst ON edges(dst);

            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY,
                prompt TEXT NOT NULL,
                meta_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS expansions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                turn INTEGER NOT NULL,
                input_word TEXT NOT NULL,
                phrase TEXT NOT NULL,
                forward_score REAL NOT NULL,
                reverse_score REAL NOT NULL,
                total_score REAL NOT NULL,
                conflict REAL NOT NULL,
                depth INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_expansions_word ON expansions(input_word, turn DESC);

            CREATE TABLE IF NOT EXISTS identities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                turn INTEGER NOT NULL,
                phrase TEXT NOT NULL,
                ww_gap REAL NOT NULL,
                reason TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS knocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                turn INTEGER NOT NULL,
                word TEXT NOT NULL,
                strength REAL NOT NULL,
                admitted INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lab_files (
                path TEXT PRIMARY KEY,
                sha256 TEXT NOT NULL,
                ingested_turn INTEGER NOT NULL,
                words INTEGER NOT NULL
            );
            """
        )
        self.set_meta("db_version", str(DB_VERSION), overwrite=False)
        self.conn.commit()

    def get_meta(self, key: str, default: str | None = None) -> str | None:
        row = self.conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return row["value"] if row else default

    def set_meta(self, key: str, value: str, *, overwrite: bool = True) -> None:
        if overwrite:
            self.conn.execute(
                "INSERT INTO meta(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, value),
            )
        else:
            self.conn.execute("INSERT OR IGNORE INTO meta(key,value) VALUES(?,?)", (key, value))

    def close(self) -> None:
        self.conn.commit()
        self.conn.close()


class Walter:
    def __init__(
        self,
        db_path: Path | str = "ww.db",
        lab_path: Path | str = "lab",
        *,
        use_lab: bool = True,
        trace: bool = False,
        max_depth: int = 1,
        now: dt.datetime | None = None,
    ):
        self.db = WWMemory(Path(db_path))
        self.lab_path = Path(lab_path)
        self.use_lab = use_lab
        self.trace = trace
        self.max_depth = max(0, max_depth)
        self._fixed_now = now is not None
        self.now = now or dt.datetime.now(dt.timezone.utc)
        self.words: dict[str, WordState] = {}
        self.by_exact: dict[str, set[str]] = defaultdict(set)
        self.by_key: dict[str, set[str]] = defaultdict(set)
        self.edges: dict[str, dict[str, float]] = defaultdict(dict)
        self.active_code: Counter[str] = Counter()
        self._fly_cache: dict[str, Counter[str]] = {}
        self._flown_this_turn: set[str] = set()
        self._recent_selected: Counter[str] = Counter()
        self.turn = int(self.db.get_meta("turn", "0") or 0)
        self.chambers = self._load_chambers()
        self._load_graph()
        self._seed_bootstrap()
        self._ensure_birth()
        if self.use_lab:
            self.ingest_lab()
        self._ensure_identity()
        self.db.conn.commit()

    # walter remembers the knife before the victim.
    def _load_graph(self) -> None:
        for row in self.db.conn.execute("SELECT * FROM words"):
            word = WordState(
                norm=row["norm"], surface=row["surface"], initial_exact=row["initial_exact"],
                initial_key=row["initial_key"], script=row["script"], role=row["role"],
                seed_mass=row["seed_mass"], user_mass=row["user_mass"], self_mass=row["self_mass"],
                lab_mass=row["lab_mass"], code_mass=row["code_mass"], exposures=row["exposures"],
                first_turn=row["first_turn"], last_turn=row["last_turn"], wins=row["wins"],
                streak=row["streak"], last_win_turn=row["last_win_turn"],
                chambers=tuple(float(row[name]) for name in CHAMBERS),
            )
            self._index_word(word)
        for row in self.db.conn.execute("SELECT src,dst,strength FROM edges"):
            self.edges[row["src"]][row["dst"]] = float(row["strength"])

    def _load_chambers(self) -> list[float]:
        raw = self.db.get_meta("chambers")
        if not raw:
            return [0.08] * 6
        try:
            values = [float(x) for x in json.loads(raw)]
        except (ValueError, TypeError, json.JSONDecodeError):
            return [0.08] * 6
        return (values + [0.08] * 6)[:6]

    def _save_chambers(self) -> None:
        self.db.set_meta("chambers", json.dumps(self.chambers))

    def _ensure_birth(self) -> None:
        ordinal = self.now.date().toordinal()
        self.db.set_meta("birth_ordinal", str(ordinal), overwrite=False)
        self.db.set_meta("birth_iso", self.now.isoformat(), overwrite=False)
        if self.db.get_meta("birth_calendar_gap") is None:
            self.db.set_meta("birth_calendar_gap", repr(self._raw_calendar_gap(self.now.date())))

    def _ensure_identity(self) -> None:
        origin = " ".join(ORIGIN_WALTER)
        self.db.set_meta("origin_walter", origin, overwrite=False)
        self.db.set_meta("current_walter", origin, overwrite=False)
        row = self.db.conn.execute("SELECT 1 FROM identities LIMIT 1").fetchone()
        if not row:
            self.db.conn.execute(
                "INSERT INTO identities(turn,phrase,ww_gap,reason,created_at) VALUES(?,?,?,?,?)",
                (self.turn, origin, 0.0, "birth", self.now.isoformat()),
            )

    def _seed_bootstrap(self) -> None:
        if self.db.get_meta("bootstrap_version") == BOOTSTRAP_VERSION:
            return
        for raw_line in BOOTSTRAP.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "::" not in line:
                continue
            raw_tags, payload = (part.strip() for part in line.split("::", 1))
            tags = [TAG_ALIASES.get(tag, tag.casefold()) for tag in raw_tags.split("+")]
            chamber = [0.0] * 6
            for tag in tags:
                if tag in CH:
                    chamber[CH[tag]] += 1.0
            if not any(chamber):
                chamber[CH["complex"]] = 0.35
            peak = max(chamber)
            if peak > 0:
                chamber = [value / peak for value in chamber]
            line_words: list[str] = []
            for token in payload.split():
                if "/" in token:
                    surface, role_code = token.rsplit("/", 1)
                    role = ROLE_NAMES.get(role_code, "unknown")
                else:
                    surface, role = token, "unknown"
                norm = normalize_word(surface)
                if not norm:
                    continue
                self._upsert_word(norm, surface, "seed", 1.0, role=role, chambers=tuple(chamber))
                line_words.append(norm)
            self._connect_window(line_words, source="seed", window=4, base=0.72)
        self.db.set_meta("bootstrap_version", BOOTSTRAP_VERSION)
        self.db.conn.commit()

    def _index_word(self, word: WordState) -> None:
        self.words[word.norm] = word
        if word.initial_exact:
            self.by_exact[word.initial_exact].add(word.norm)
        if word.initial_key:
            self.by_key[word.initial_key].add(word.norm)

    def _upsert_word(
        self,
        norm: str,
        surface: str,
        source: str,
        amount: float,
        *,
        role: str | None = None,
        chambers: Sequence[float] | None = None,
    ) -> WordState:
        norm = normalize_word(norm)
        if not norm:
            raise WalterError("empty word entered the room")
        exact = first_alpha(norm)
        key = initial_key(exact)
        script = script_of(norm)
        word = self.words.get(norm)
        if word is None:
            vector = tuple(chambers or self._hash_chambers(norm))
            word = WordState(
                norm=norm,
                surface=surface,
                initial_exact=exact,
                initial_key=key,
                script=script,
                role=role or infer_role(norm),
                first_turn=self.turn,
                last_turn=self.turn,
                chambers=vector,
            )
            self._index_word(word)
        else:
            word.surface = surface or word.surface
            if role and word.role == "unknown":
                word.role = role
            if chambers is not None:
                old_weight = max(0.25, word.exposures)
                new_weight = max(0.05, amount)
                word.chambers = tuple(
                    clamp((old * old_weight + float(new) * new_weight) / (old_weight + new_weight), 0.0, 1.5)
                    for old, new in zip(word.chambers, chambers)
                )
        if source == "seed":
            word.seed_mass = max(word.seed_mass, amount)
        elif source == "user":
            word.user_mass += amount
        elif source == "self":
            word.self_mass = min(20.0, word.self_mass + amount)
        elif source == "lab":
            word.lab_mass = min(50.0, word.lab_mass + amount)
        elif source == "code":
            word.code_mass = min(8.0, word.code_mass + amount)
        word.exposures += amount
        word.last_turn = self.turn
        self._persist_word(word)
        return word

    def _persist_word(self, word: WordState) -> None:
        self.db.conn.execute(
            """
            INSERT INTO words(
                norm,surface,initial_exact,initial_key,script,role,
                seed_mass,user_mass,self_mass,lab_mass,code_mass,exposures,
                first_turn,last_turn,wins,streak,last_win_turn,
                fear,love,rage,void,flow,complex
            ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(norm) DO UPDATE SET
                surface=excluded.surface, initial_exact=excluded.initial_exact,
                initial_key=excluded.initial_key, script=excluded.script, role=excluded.role,
                seed_mass=excluded.seed_mass, user_mass=excluded.user_mass,
                self_mass=excluded.self_mass, lab_mass=excluded.lab_mass,
                code_mass=excluded.code_mass, exposures=excluded.exposures,
                first_turn=excluded.first_turn, last_turn=excluded.last_turn,
                wins=excluded.wins, streak=excluded.streak, last_win_turn=excluded.last_win_turn,
                fear=excluded.fear, love=excluded.love, rage=excluded.rage,
                void=excluded.void, flow=excluded.flow, complex=excluded.complex
            """,
            (
                word.norm, word.surface, word.initial_exact, word.initial_key, word.script, word.role,
                word.seed_mass, word.user_mass, word.self_mass, word.lab_mass, word.code_mass,
                word.exposures, word.first_turn, word.last_turn, word.wins, word.streak,
                word.last_win_turn, *word.chambers,
            ),
        )

    def _hash_chambers(self, word: str) -> tuple[float, ...]:
        values = [0.04 + 0.12 * stable_unit(word, name) for name in CHAMBERS]
        values[CH["complex"]] += 0.08
        return tuple(values)

    def _edge(self, src: str, dst: str) -> float:
        return self.edges.get(src, {}).get(dst, 0.0)

    def _add_edge(self, src: str, dst: str, amount: float, *, floor: bool = False) -> None:
        if not src or not dst or src == dst:
            return
        old = self.edges[src].get(dst, 0.0)
        value = max(old, amount) if floor else min(64.0, old + amount)
        self.edges[src][dst] = value
        self.db.conn.execute(
            """
            INSERT INTO edges(src,dst,strength,last_turn) VALUES(?,?,?,?)
            ON CONFLICT(src,dst) DO UPDATE SET strength=excluded.strength,last_turn=excluded.last_turn
            """,
            (src, dst, value, self.turn),
        )

    def _connect_window(self, words: Sequence[str], *, source: str, window: int, base: float) -> None:
        for i, src in enumerate(words):
            for distance in range(1, window + 1):
                j = i + distance
                if j >= len(words):
                    break
                dst = words[j]
                amount = base / distance
                self._add_edge(src, dst, amount, floor=(source == "seed"))
                self._add_edge(dst, src, amount * 0.72, floor=(source == "seed"))

    # the lab is exposure. the database is the alibi.
    def ingest_lab(self, force: bool = False) -> int:
        self.lab_path.mkdir(parents=True, exist_ok=True)
        ingested = 0
        for path in sorted(self.lab_path.rglob("*")):
            if not path.is_file() or path.suffix.casefold() not in {".txt", ".md"}:
                continue
            try:
                raw = path.read_bytes()
            except OSError:
                continue
            digest = hashlib.sha256(raw).hexdigest()
            key = str(path.resolve())
            row = self.db.conn.execute("SELECT sha256 FROM lab_files WHERE path=?", (key,)).fetchone()
            if row and row["sha256"] == digest and not force:
                continue
            text = raw.decode("utf-8", errors="replace")
            words = extract_words(text)
            known_vectors = [self.words[w].chambers for w in words if w in self.words]
            inherited = mean_vector(known_vectors) if known_vectors else None
            for word in words:
                self._upsert_word(word, word, "lab", 0.18, chambers=inherited)
            self._connect_window(words, source="lab", window=5, base=0.13)
            self.db.conn.execute(
                """
                INSERT INTO lab_files(path,sha256,ingested_turn,words) VALUES(?,?,?,?)
                ON CONFLICT(path) DO UPDATE SET sha256=excluded.sha256,
                    ingested_turn=excluded.ingested_turn,words=excluded.words
                """,
                (key, digest, self.turn, len(words)),
            )
            ingested += 1
        self.db.conn.commit()
        return ingested

    def _raw_calendar_gap(self, date: dt.date) -> float:
        year_days = 366 if calendar.isleap(date.year) else 365
        solar = (date.timetuple().tm_yday - 1) / year_days
        metonic = ((date - EPOCH).days / 6939.688) % 1.0
        return math.sin(2.0 * math.pi * (solar - metonic))

    def calendar_field(self) -> CalendarField:
        date = self.now.date()
        gap = self._raw_calendar_gap(date)
        birth_gap = float(self.db.get_meta("birth_calendar_gap", "0") or 0.0)
        birth_ordinal = int(self.db.get_meta("birth_ordinal", str(date.toordinal())) or date.toordinal())
        age_days = max(0, date.toordinal() - birth_ordinal)
        personal = clamp(abs(gap - birth_gap) / 2.0, 0.0, 1.0)
        prophecy = max(0.0, gap)
        retrodiction = max(0.0, -gap)
        birth_date = dt.date.fromordinal(birth_ordinal)
        try:
            anniversary = dt.date(date.year, birth_date.month, birth_date.day)
        except ValueError:
            anniversary = dt.date(date.year, 3, 1)
        delta = abs((date - anniversary).days)
        delta = min(delta, abs(delta - (366 if calendar.isleap(date.year) else 365)))
        pulse = math.exp(-delta / 5.0)
        return CalendarField(gap, personal, prophecy, retrodiction, pulse, age_days)

    def _context_vector(self, context: Sequence[str]) -> tuple[float, ...]:
        vectors = [self.words[word].chambers for word in context if word in self.words]
        if not vectors:
            return tuple(self.chambers)
        prompt = mean_vector(vectors)
        return tuple(0.65 * p + 0.35 * s for p, s in zip(prompt, self.chambers))

    def _update_chambers(self, prompt: str, words: Sequence[str]) -> None:
        prompt_vector = self._context_vector(words)
        intensity = 1.0
        intensity += min(0.5, prompt.count("!") * 0.08)
        if "?" in prompt:
            prompt_vector = tuple(
                value + (0.12 if i in {CH["fear"], CH["complex"]} else 0.0)
                for i, value in enumerate(prompt_vector)
            )
        if "..." in prompt or "…" in prompt:
            prompt_vector = tuple(
                value + (0.14 if i == CH["void"] else 0.0)
                for i, value in enumerate(prompt_vector)
            )
        for i in range(6):
            self.chambers[i] = clamp(0.82 * self.chambers[i] + 0.18 * prompt_vector[i] * intensity, 0.0, 1.5)
        self._save_chambers()

    # if it ran, walter reads the fingerprints.
    def fly(self, organ: str) -> Counter[str]:
        if organ in self._flown_this_turn:
            return self._fly_cache.get(organ, Counter())
        self._flown_this_turn.add(organ)
        if organ in self._fly_cache:
            words = self._fly_cache[organ]
        else:
            target = getattr(type(self), organ, None)
            if target is None:
                return Counter()
            try:
                lines, start = inspect.getsourcelines(target)
                source = "".join(lines)
                body = Path(__file__).read_text(encoding="utf-8").splitlines(keepends=True)
                before: list[str] = []
                cursor = start - 2
                while cursor >= 0 and body[cursor].lstrip().startswith("#"):
                    before.insert(0, body[cursor])
                    cursor -= 1
                source = textwrap.dedent("".join(before) + source)
            except (OSError, TypeError, UnicodeError):
                return Counter()
            words = self._source_words(source)
            self._fly_cache[organ] = words
        for word, count in words.items():
            self.active_code[word] += min(3, count)
            if word not in CODE_STOPWORDS and len(word) >= 3:
                self._upsert_word(word, word, "code", min(0.06, 0.015 * count))
        return words

    def _source_words(self, source: str) -> Counter[str]:
        found: Counter[str] = Counter()
        try:
            stream = io.StringIO(source)
            tokens = tokenize.generate_tokens(stream.readline)
            for token in tokens:
                if token.type == tokenize.NAME:
                    parts = re.sub(r"([a-z])([A-Z])", r"\1 \2", token.string).replace("_", " ")
                    for word in extract_words(parts):
                        if word not in CODE_STOPWORDS and len(word) >= 3:
                            found[word] += 1
                elif token.type == tokenize.COMMENT:
                    for word in extract_words(token.string.lstrip("#")):
                        if word not in CODE_STOPWORDS and len(word) >= 3:
                            found[word] += 2
                elif token.type == tokenize.STRING:
                    try:
                        literal = ast.literal_eval(token.string)
                    except Exception:
                        literal = ""
                    if isinstance(literal, str) and len(literal) < 220:
                        for word in extract_words(literal):
                            if word not in CODE_STOPWORDS and len(word) >= 3:
                                found[word] += 1
        except (tokenize.TokenError, IndentationError):
            return found
        return found

    # a new word knocks. walter has opinions about doors.
    def walter_knocks(self, word: str, context: Sequence[str]) -> float:
        self.fly("walter_knocks")
        known = self.words.get(word)
        exposures = known.exposures if known else 0.0
        novelty = 1.0 / (1.0 + exposures)
        length = clamp((len(letters_only(word)) - 2) / 10.0, 0.0, 1.0)
        context_affinity = 0.0
        if known and context:
            context_affinity = max(
                (self._edge(word, other) + self._edge(other, word)) * 0.5
                for other in context if other != word
            ) if any(other != word for other in context) else 0.0
        isolation = 1.0 / (1.0 + context_affinity)
        vector = known.chambers if known else self._hash_chambers(word)
        charge = clamp(max(vector) + 0.35 * vector_cosine(vector, self.chambers), 0.0, 1.4) / 1.4
        strength = clamp(0.45 * novelty + 0.22 * charge + 0.20 * isolation + 0.13 * length, 0.0, 1.0)
        admitted = strength >= 0.58
        self.db.conn.execute(
            "INSERT INTO knocks(turn,word,strength,admitted,created_at) VALUES(?,?,?,?,?)",
            (self.turn, word, strength, int(admitted), self.now.isoformat()),
        )
        return strength

    def _capture_prompt(self, prompt: str) -> tuple[list[str], dict[str, float], float]:
        words = extract_words(prompt)
        if not words:
            return [], {}, 0.0
        known_vectors = [self.words[word].chambers for word in words if word in self.words]
        inherited = mean_vector(known_vectors) if known_vectors else self._context_vector([])
        knocks: dict[str, float] = {}
        new_count = 0
        for word in words:
            if word not in self.words:
                new_count += 1
            knock = self.walter_knocks(word, words)
            knocks[word] = max(knocks.get(word, 0.0), knock)
            amount = 1.0 + (0.75 * knock if knock >= 0.58 else 0.0)
            self._upsert_word(word, word, "user", amount, chambers=inherited)
        self._connect_window(words, source="user", window=5, base=0.46)
        self._update_chambers(prompt, words)
        novelty = new_count / max(1, len(words))
        return words, knocks, novelty

    def _candidate_pool(self, glyph: str, target_script: str) -> list[WordState]:
        exact = strip_marks(glyph)
        key = initial_key(exact)
        norms: set[str] = set(self.by_exact.get(exact, set()))
        norms.update(self.by_key.get(key, set()))
        if not norms and key:
            for bucket_key, bucket in self.by_key.items():
                if bucket_key.startswith(key[:1]) or key.startswith(bucket_key[:1]):
                    norms.update(bucket)
        candidates = [self.words[norm] for norm in norms if norm in self.words]
        if not candidates:
            fallback = normalize_word(glyph)
            word = self._upsert_word(fallback, fallback, "self", 0.02, role="unknown")
            candidates = [word]
        candidates.sort(
            key=lambda word: (
                word.initial_exact == exact,
                word.initial_key == key,
                word.script == target_script,
                word.total_mass,
            ),
            reverse=True,
        )
        return candidates[:64]

    def _prompt_affinity(self, candidate: str, context: Sequence[str]) -> float:
        if not context:
            return 0.0
        values = []
        for word in context:
            if word == candidate:
                continue
            values.append(0.62 * self._edge(candidate, word) + 0.38 * self._edge(word, candidate))
        if not values:
            return 0.0
        values.sort(reverse=True)
        return sum(values[:3]) / min(3, len(values))

    # softmax went to rehab. blue stayed home.
    def bluemath(self, word: WordState, raw: float, meta: MetaState) -> float:
        self.fly("bluemath")
        dose = clamp(raw + 2.4, 0.01, 9.0)
        pressure = 1.0 + 0.20 * meta.presence + 0.22 * abs(meta.calendar.gap) + 0.18 * meta.conflict
        blue = math.pow(dose, pressure)
        obsession = 0.16 * math.log1p(word.wins)
        recent = max(0, 5 - (self.turn - word.last_win_turn)) / 5.0
        rehab = 0.34 * math.pow(max(0, word.streak - 2), 1.25) + 0.22 * recent
        provenance = 0.08 * math.tanh(word.provenance_ratio / 4.0)
        return blue + obsession + provenance - rehab

    def _raw_candidate_score(
        self,
        candidate: WordState,
        glyph: str,
        position: int,
        total: int,
        context: Sequence[str],
        context_vector: Sequence[float],
        previous: str | None,
        next_word: str | None,
        used: set[str],
        meta: MetaState,
        input_word: str,
    ) -> float:
        exact = strip_marks(glyph)
        key = initial_key(exact)
        score = 0.0
        score += 1.65 if candidate.initial_exact == exact else 0.0
        score += 0.78 if candidate.initial_key == key else -0.25
        score += 0.36 if candidate.script == script_of(input_word) else 0.0
        score += 0.34 * math.log1p(max(0.0, candidate.total_mass))
        score += 0.70 * clamp(self._prompt_affinity(candidate.norm, context), 0.0, 2.0)
        score += 0.58 * vector_cosine(candidate.chambers, context_vector)
        score += 0.46 * role_fit(candidate.role, position, total)
        if previous:
            score += 0.88 * clamp(self._edge(previous, candidate.norm), 0.0, 2.4)
        if next_word:
            score += 0.88 * clamp(self._edge(candidate.norm, next_word), 0.0, 2.4)
        if candidate.norm in used:
            score -= 2.2
        if candidate.norm == input_word:
            score -= 1.35
        score += 0.08 * self.active_code.get(candidate.norm, 0)
        novelty = 1.0 / (1.0 + candidate.exposures)
        score += 0.28 * meta.calendar.prophecy * novelty
        score += 0.18 * meta.calendar.retrodiction * math.tanh(candidate.wins / 3.0)
        score += 0.14 * stable_unit(candidate.norm, f"{input_word}:{position}")
        return score

    # left hand first. Walter has a system.
    def walt(
        self,
        input_word: str,
        glyphs: Sequence[str],
        context: Sequence[str],
        meta: MetaState,
        beam_size: int = 40,
    ) -> list[PathScore]:
        self.fly("walt")
        context_vector = self._context_vector(context)
        beam = [PathScore((), 0.0)]
        for position, glyph in enumerate(glyphs):
            candidates = self._candidate_pool(glyph, script_of(input_word))
            expanded: list[PathScore] = []
            for path in beam:
                previous = path.words[-1] if path.words else None
                used = set(path.words)
                for candidate in candidates:
                    raw = self._raw_candidate_score(
                        candidate, glyph, position, len(glyphs), context, context_vector,
                        previous, None, used, meta, input_word,
                    )
                    score = path.score + self.bluemath(candidate, raw, meta)
                    expanded.append(PathScore(path.words + (candidate.norm,), score))
            expanded.sort(key=lambda item: item.score, reverse=True)
            beam = expanded[:beam_size]
        return beam

    # right hand checks the stuff. noone leaves early.
    def rewalt(
        self,
        input_word: str,
        glyphs: Sequence[str],
        context: Sequence[str],
        meta: MetaState,
        beam_size: int = 40,
    ) -> list[PathScore]:
        self.fly("rewalt")
        context_vector = self._context_vector(context)
        beam = [PathScore((), 0.0)]
        positions = list(range(len(glyphs) - 1, -1, -1))
        for position in positions:
            glyph = glyphs[position]
            candidates = self._candidate_pool(glyph, script_of(input_word))
            expanded: list[PathScore] = []
            for path in beam:
                next_word = path.words[0] if path.words else None
                used = set(path.words)
                for candidate in candidates:
                    raw = self._raw_candidate_score(
                        candidate, glyph, position, len(glyphs), context, context_vector,
                        None, next_word, used, meta, input_word,
                    )
                    score = path.score + self.bluemath(candidate, raw, meta)
                    expanded.append(PathScore((candidate.norm,) + path.words, score))
            expanded.sort(key=lambda item: item.score, reverse=True)
            beam = expanded[:beam_size]
        return beam

    def _path_score(
        self,
        path: Sequence[str],
        context: Sequence[str],
        meta: MetaState,
        *,
        reverse: bool,
    ) -> float:
        if not path:
            return -999.0
        sequence = list(reversed(path)) if reverse else list(path)
        score = 0.0
        for i, word in enumerate(sequence):
            state = self.words[word]
            score += 0.22 * math.log1p(state.total_mass)
            score += 0.34 * self._prompt_affinity(word, context)
            if i:
                previous = sequence[i - 1]
                score += 0.84 * clamp(self._edge(previous, word), 0.0, 2.5)
        score += self._sentence_score(path)
        if reverse:
            score *= 0.88 + 0.24 * meta.reverse_bias
        else:
            score *= 0.88 + 0.24 * meta.forward_bias
        return score

    def _sentence_score(self, path: Sequence[str]) -> float:
        if not path:
            return -2.0
        score = 0.0
        vectors = []
        for i, norm in enumerate(path):
            word = self.words[norm]
            vectors.append(word.chambers)
            score += 0.38 * role_fit(word.role, i, len(path))
            if i:
                prev = self.words[path[i - 1]]
                score += 0.42 * ROLE_TRANSITIONS.get((prev.role, word.role), 0.0)
        center = mean_vector(vectors)
        score += 0.48 * sum(vector_cosine(vector, center) for vector in vectors) / len(vectors)
        score -= 0.62 * (len(path) - len(set(path)))
        return score

    def _phrase_penalty(self, input_word: str, path: Sequence[str]) -> float:
        phrase = " ".join(path).casefold()
        rows = self.db.conn.execute(
            "SELECT phrase FROM expansions WHERE input_word=? ORDER BY turn DESC LIMIT 8",
            (input_word,),
        ).fetchall()
        penalty = 0.0
        for age, row in enumerate(rows):
            if row["phrase"].casefold() == phrase:
                penalty += 2.4 / (1 + age)
        return penalty

    def _collapse_paths(
        self,
        input_word: str,
        forward: Sequence[PathScore],
        reverse: Sequence[PathScore],
        context: Sequence[str],
        meta: MetaState,
    ) -> tuple[tuple[str, ...], float, float, float, float]:
        if not forward or not reverse:
            raise WalterError("walt and rewalt left separate crime scenes")
        best_f = forward[0].words
        best_r = reverse[0].words
        position_agreement = sum(a == b for a, b in zip(best_f, best_r)) / max(1, len(best_f))
        set_agreement = len(set(best_f) & set(best_r)) / max(1, len(set(best_f) | set(best_r)))
        conflict = clamp(1.0 - (0.72 * position_agreement + 0.28 * set_agreement), 0.0, 1.0)
        pool: dict[tuple[str, ...], None] = {}
        for item in list(forward[:18]) + list(reverse[:18]):
            pool[item.words] = None
        candidates: list[tuple[float, tuple[str, ...], float, float]] = []
        for path in pool:
            fscore = self._path_score(path, context, meta, reverse=False)
            rscore = self._path_score(path, context, meta, reverse=True)
            consensus = 0.0
            consensus += 0.38 * sum(a == b for a, b in zip(path, best_f)) / max(1, len(path))
            consensus += 0.38 * sum(a == b for a, b in zip(path, best_r)) / max(1, len(path))
            total = meta.forward_bias * fscore + meta.reverse_bias * rscore + consensus
            total -= self._phrase_penalty(input_word, path)
            candidates.append((total, path, fscore, rscore))
        candidates.sort(key=lambda item: item[0], reverse=True)
        total, path, fscore, rscore = candidates[0]
        return path, fscore, rscore, total, conflict

    def _identity_gap(self, phrase: str) -> float:
        origin = (self.db.get_meta("origin_walter", "") or "").split()
        current = phrase.split()
        position = 1.0 - sum(a == b for a, b in zip(origin, current)) / max(1, len(origin))
        overlap = 1.0 - len(set(origin) & set(current)) / max(1, len(set(origin) | set(current)))
        chamber_origin = mean_vector(self.words[w].chambers for w in origin if w in self.words)
        chamber_current = mean_vector(self.words[w].chambers for w in current if w in self.words)
        emotional = (1.0 - vector_cosine(chamber_origin, chamber_current)) * 0.5
        return clamp(0.58 * position + 0.28 * overlap + 0.14 * emotional, 0.0, 1.0)

    # the first w remembers. the second w has been busy.
    def meta_walter(
        self,
        context: Sequence[str],
        *,
        novelty: float,
        conflict: float,
        knock: float = 0.0,
    ) -> MetaState:
        self.fly("meta_walter")
        calendar_state = self.calendar_field()
        current = self.db.get_meta("current_walter", " ".join(ORIGIN_WALTER)) or " ".join(ORIGIN_WALTER)
        ww_gap = self._identity_gap(current)
        total_user = sum(word.user_mass for word in self.words.values())
        total_self = sum(word.self_mass + word.code_mass for word in self.words.values())
        ratio = total_user / max(1.0, total_self)
        code_presence = clamp(len(self._flown_this_turn) / 7.0, 0.0, 1.0)
        age_presence = 1.0 - math.exp(-(calendar_state.age_days + self.turn + 1) / 28.0)
        presence = clamp(0.62 * age_presence + 0.38 * code_presence, 0.0, 1.0)
        recursion = clamp(
            0.12 + 0.25 * conflict + 0.18 * novelty + 0.18 * ww_gap
            + 0.08 * calendar_state.personal_dissonance + 0.08 * max(self.chambers)
            + 0.28 * knock + 0.06 * calendar_state.anniversary,
            0.0, 1.0,
        )
        forward_bias = 0.5 + 0.22 * calendar_state.prophecy + 0.10 * novelty
        reverse_bias = 0.5 + 0.22 * calendar_state.retrodiction + 0.10 * ww_gap
        scale = forward_bias + reverse_bias
        return MetaState(
            turn=self.turn,
            calendar=calendar_state,
            presence=presence,
            ww_gap=ww_gap,
            user_self_ratio=ratio,
            novelty=novelty,
            knock=knock,
            conflict=conflict,
            recursion_pressure=recursion,
            forward_bias=forward_bias / scale,
            reverse_bias=reverse_bias / scale,
        )

    def _provisional_meta(self, context: Sequence[str], novelty: float, knock: float = 0.0) -> MetaState:
        return self.meta_walter(context, novelty=novelty, conflict=0.5, knock=knock)

    def expand_word(
        self,
        input_word: str,
        context: Sequence[str],
        *,
        depth: int = 0,
        novelty: float = 0.0,
        knock: float = 0.0,
        learn: bool = True,
        allow_recursion: bool = True,
    ) -> Expansion:
        norm = normalize_word(input_word)
        glyphs = letters_only(norm)
        if not glyphs:
            return Expansion(norm, (), 0.0, 0.0, 0.0, 0.0, depth)
        provisional = self._provisional_meta(context, novelty, knock)
        forward = self.walt(norm, glyphs, context, provisional)
        reverse = self.rewalt(norm, glyphs, context, provisional)
        first_conflict = clamp(
            1.0 - sum(a == b for a, b in zip(forward[0].words, reverse[0].words)) / max(1, len(glyphs)),
            0.0, 1.0,
        )
        meta = self.meta_walter(context, novelty=novelty, conflict=first_conflict, knock=knock)
        path, fscore, rscore, total, conflict = self._collapse_paths(
            norm, forward, reverse, context, meta,
        )
        expansion = Expansion(norm, path, fscore, rscore, total, conflict, depth)
        if learn:
            self._learn_expansion(expansion, context)
            self._record_expansion(expansion)
        if allow_recursion and depth < self.max_depth:
            gate = meta.recursion_pressure + 0.18 * conflict
            if gate >= 0.54 and path:
                child_norm = self._recursive_target(path, context)
                if child_norm and child_norm != norm and len(letters_only(child_norm)) <= 12:
                    child = self.expand_word(
                        child_norm,
                        list(context) + list(path),
                        depth=depth + 1,
                        novelty=novelty * 0.5,
                        knock=knock * 0.5,
                        learn=learn,
                        allow_recursion=False,
                    )
                    expansion.children.append(child)
        return expansion

    def _recursive_target(self, path: Sequence[str], context: Sequence[str]) -> str | None:
        ranked = []
        state_vector = self._context_vector(context)
        for norm in path:
            word = self.words[norm]
            charge = max(word.chambers) + 0.4 * vector_cosine(word.chambers, state_vector)
            charge += 0.12 * math.log1p(word.user_mass)
            ranked.append((charge, norm))
        ranked.sort(reverse=True)
        return ranked[0][1] if ranked else None

    def _learn_expansion(self, expansion: Expansion, context: Sequence[str]) -> None:
        for i, norm in enumerate(expansion.words):
            word = self.words[norm]
            word.self_mass = min(20.0, word.self_mass + 0.055)
            word.wins += 1.0
            if self.turn - word.last_win_turn <= 1:
                word.streak += 1
            else:
                word.streak = 1
            word.last_win_turn = self.turn
            self._recent_selected[norm] += 1
            self._persist_word(word)
            if i:
                self._add_edge(expansion.words[i - 1], norm, 0.075)
            for source in context[:8]:
                self._add_edge(source, norm, 0.028)
                self._add_edge(norm, source, 0.014)

    def _record_expansion(self, expansion: Expansion) -> None:
        self.db.conn.execute(
            """
            INSERT INTO expansions(
                turn,input_word,phrase,forward_score,reverse_score,total_score,conflict,depth,created_at
            ) VALUES(?,?,?,?,?,?,?,?,?)
            """,
            (
                self.turn, expansion.source, " ".join(expansion.words), expansion.forward_score,
                expansion.reverse_score, expansion.total_score, expansion.conflict,
                expansion.depth, self.now.isoformat(),
            ),
        )

    def _reidentify(self, context: Sequence[str], reason: str) -> tuple[str, float]:
        expansion = self.expand_word(
            "walter", context, depth=0, novelty=0.0, learn=False, allow_recursion=False,
        )
        phrase = " ".join(expansion.words) if expansion.words else " ".join(ORIGIN_WALTER)
        gap = self._identity_gap(phrase)
        self.db.set_meta("current_walter", phrase)
        self.db.conn.execute(
            "INSERT INTO identities(turn,phrase,ww_gap,reason,created_at) VALUES(?,?,?,?,?)",
            (self.turn, phrase, gap, reason, self.now.isoformat()),
        )
        return phrase, gap

    def speak(self, prompt: str) -> tuple[list[Expansion], MetaState]:
        if not self._fixed_now:
            self.now = dt.datetime.now(dt.timezone.utc)
        prompt = prompt.strip()
        if not prompt:
            return [], self._provisional_meta([], 0.0)
        self.turn += 1
        self.db.set_meta("turn", str(self.turn))
        self._flown_this_turn.clear()
        self.active_code.clear()
        self._recent_selected.clear()
        words, knock_map, novelty = self._capture_prompt(prompt)
        knock = max(knock_map.values(), default=0.0)
        expansions: list[Expansion] = []
        conflicts = []
        for word in words:
            expansion = self.expand_word(
                word, words, novelty=novelty, knock=knock_map.get(word, 0.0)
            )
            expansions.append(expansion)
            conflicts.append(expansion.conflict)
        mean_conflict = sum(conflicts) / max(1, len(conflicts))
        identity, gap = self._reidentify(words + [w for exp in expansions for w in exp.words], "turn")
        meta = self.meta_walter(words, novelty=novelty, conflict=mean_conflict, knock=knock)
        meta.ww_gap = gap
        payload = {
            "knock": knock,
            "identity": identity,
            "chambers": dict(zip(CHAMBERS, self.chambers)),
            "calendar_gap": meta.calendar.gap,
            "personal_dissonance": meta.calendar.personal_dissonance,
            "presence": meta.presence,
            "ww_gap": meta.ww_gap,
            "conflict": meta.conflict,
            "recursion_pressure": meta.recursion_pressure,
        }
        self.db.conn.execute(
            "INSERT OR REPLACE INTO turns(id,prompt,meta_json,created_at) VALUES(?,?,?,?)",
            (self.turn, prompt, json.dumps(payload, ensure_ascii=False), self.now.isoformat()),
        )
        self.db.conn.commit()
        return expansions, meta

    def identity(self) -> dict[str, object]:
        current = self.db.get_meta("current_walter", " ".join(ORIGIN_WALTER)) or " ".join(ORIGIN_WALTER)
        origin = self.db.get_meta("origin_walter", " ".join(ORIGIN_WALTER)) or " ".join(ORIGIN_WALTER)
        return {
            "origin": origin,
            "current": current,
            "ww_gap": self._identity_gap(current),
            "birth": self.db.get_meta("birth_iso"),
            "turn": self.turn,
        }

    def telemetry(self, meta: MetaState | None = None) -> str:
        meta = meta or self._provisional_meta([], 0.0)
        chamber = max(zip(CHAMBERS, self.chambers), key=lambda item: item[1])
        return (
            f"walt:{meta.forward_bias:.2f} rewalt:{meta.reverse_bias:.2f} "
            f"conflict:{meta.conflict:.2f} knock:{meta.knock:.2f} ww_gap:{meta.ww_gap:.2f} "
            f"presence:{meta.presence:.2f} calendar:{meta.calendar.gap:+.2f} "
            f"{chamber[0]}:{chamber[1]:.2f}"
        )

    def close(self) -> None:
        self.db.close()


def render_expansion(expansion: Expansion, indent: int = 0) -> list[str]:
    prefix = "  " * indent
    label = expansion.source.upper()
    line = f"{prefix}{label} — {expansion.phrase}"
    lines = [line]
    for child in expansion.children:
        lines.extend(render_expansion(child, indent + 1))
    return lines


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="walter",
        description="word attention lexical transmutation emergent resonance",
    )
    parser.add_argument("prompt", nargs="*", help="words for walter to take apart")
    parser.add_argument("--db", default="ww.db", help="memory path. yes, ww.")
    parser.add_argument("--lab", default="lab", help="environmental text folder")
    parser.add_argument("--no-lab", action="store_true", help="leave the lab locked")
    parser.add_argument("--depth", type=int, default=1, help="maximum recursive descent")
    parser.add_argument("--trace", action="store_true", help="show the fingerprints")
    parser.add_argument("--who", action="store_true", help="show both w's")
    return parser


def repl(walter: Walter) -> int:
    print("WALTER — Word Attention Lexical Transmutation Emergent Resonance")
    print("ww.db is listening. /who /state /lab /quit")
    while True:
        try:
            prompt = input("\n>>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not prompt:
            continue
        if prompt in {"/quit", "/exit", ":q"}:
            return 0
        if prompt == "/who":
            info = walter.identity()
            print(f"origin  — {info['origin']}.")
            print(f"current — {info['current']}.")
            print(f"ww_gap  — {info['ww_gap']:.3f}")
            continue
        if prompt == "/state":
            print(walter.telemetry())
            continue
        if prompt == "/lab":
            count = walter.ingest_lab(force=False)
            print(f"lab exposures: {count}")
            continue
        expansions, meta = walter.speak(prompt)
        for expansion in expansions:
            for line in render_expansion(expansion):
                print(line)
        if walter.trace:
            print(f"[{walter.telemetry(meta)}]")


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    walter = Walter(
        db_path=args.db,
        lab_path=args.lab,
        use_lab=not args.no_lab,
        trace=args.trace,
        max_depth=args.depth,
    )
    try:
        if args.who:
            info = walter.identity()
            print(json.dumps(info, ensure_ascii=False, indent=2))
            return 0
        if args.prompt:
            prompt = " ".join(args.prompt)
            expansions, meta = walter.speak(prompt)
            for expansion in expansions:
                for line in render_expansion(expansion):
                    print(line)
            if args.trace:
                print(f"[{walter.telemetry(meta)}]")
            return 0
        return repl(walter)
    finally:
        walter.close()


if __name__ == "__main__":
    raise SystemExit(main())
