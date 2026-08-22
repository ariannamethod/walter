#!/usr/bin/env python3
"""
WALTER — Word Attention Lexical Transmutation Emergent Resonance.
by Arianna Method.  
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
import time
import tokenize
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

VERSION = "0.2.0"
DB_VERSION = 2
BOOTSTRAP_VERSION = "walter-bootstrap-2"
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
CANDIDATE_LIMIT = 96
KNOCK_PATHS = 24
WITNESS_PATHS = 18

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
COMPLEX+RAGE :: knock/v knocks/v door/n witness/n collapse/v choose/v decides/v dosage/n obsession/n relapse/n rehab/n blue/a math/n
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

# more drawers. same basement.
BOOTSTRAP_V2 = r"""
MIND+COMPLEX :: abstraction/n agency/n answer/n awareness/n belief/n cognition/n concept/n consciousness/n contour/n decision/n definition/n doubt/n idea/n intention/n interpretation/n intuition/n knowledge/n logic/n model/n notion/n perception/n reason/n recognition/n reflection/n representation/n subject/n thought/n understanding/n viewpoint/n
MIND+COMPLEX :: anomaly/n argument/n assumption/n category/n contradiction/n criterion/n deduction/n distinction/n evidence/n explanation/n hypothesis/n implication/n premise/n principle/n proof/n question/n theorem/n truth/n variable/n verdict/n
MEMORY+VOID :: archive/n afterimage/n biography/n bruise/n continuity/n diary/n fossil/n ghost/n history/n inheritance/n imprint/n lineage/n memorial/n recollection/n record/n remainder/n repetition/n revenant/n snapshot/n testimony/n witness/n
MEMORY+LOVE :: cherish/v cling/v forgive/v keep/v recall/v recognize/v recover/v remember/v retain/v revisit/v save/v treasure/v carry/v inherit/v return/v
RELATION+LOVE :: attachment/n bond/n companion/n connection/n encounter/n friendship/n kinship/n nearness/n promise/n reciprocity/n relation/n shelter/n solidarity/n union/n welcome/n
RELATION+LOVE :: adore/v approach/v belong/v comfort/v connect/v encounter/v forgive/v gather/v greet/v hold/v join/v kiss/v meet/v protect/v receive/v remain/v shelter/v stay/v trust/v
MOTION+FLOW :: acceleration/n arc/n arrival/n ascent/n circulation/n course/n descent/n escape/n flight/n gait/n journey/n migration/n path/n pivot/n route/n spiral/n turn/n vector/n wandering/n
MOTION+FLOW :: advance/v arrive/v bend/v circulate/v cross/v descend/v drift/v escape/v float/v fly/v follow/v migrate/v orbit/v pass/v rise/v rotate/v run/v slide/v spiral/v travel/v wander/v
PRESSURE+RAGE :: attack/n collision/n compression/n defiance/n fracture/n impact/n resistance/n revolt/n shock/n strain/n stress/n rupture/n rebellion/n refusal/n
PRESSURE+RAGE :: attack/v crack/v crush/v defy/v explode/v fight/v fracture/v ignite/v pierce/v push/v rebel/v reject/v resist/v shatter/v split/v tear/v
FEAR+VOID :: abyss/n anxiety/n caution/n dread/n exposure/n panic/n peril/n suspicion/n vertigo/n vulnerability/n nightmare/n omen/n uncertainty/n
FEAR+VOID :: avoid/v conceal/v freeze/v hesitate/v hide/v recoil/v retreat/v shake/v suspect/v warn/v withdraw/v
BODY+VOID :: ankle/n artery/n back/n blood/n brain/n collarbone/n eye/n face/n finger/n flesh/n heartbeat/n jaw/n lung/n muscle/n rib/n shoulder/n skull/n spine/n tongue/n vein/n
BODY+FLOW :: blink/v bleed/v breathe/v clench/v cough/v crawl/v exhale/v inhale/v pulse/v reach/v shake/v shiver/v swallow/v tremble/v walk/v
TIME+COMPLEX :: afterward/r before/r beginning/n duration/n epoch/n instant/n interval/n lateness/n moment/n noon/n origin/n recurrence/n sequence/n simultaneity/n sunrise/n sunset/n timeline/n while/n
TIME+COMPLEX :: ancient/a early/a eternal/a immediate/a late/a periodic/a previous/a recent/a recurring/a sudden/a temporary/a timeless/a
SPEECH+COMPLEX :: accent/n articulation/n clause/n dialogue/n diction/n discourse/n grammar/n idiom/n metaphor/n narrative/n pronunciation/n question/n reply/n rhetoric/n stanza/n statement/n syllable/n utterance/n vocabulary/n
SPEECH+COMPLEX :: articulate/v confess/v declare/v describe/v explain/v interrupt/v mention/v pronounce/v quote/v recite/v repeat/v reply/v reveal/v sing/v stutter/v translate/v utter/v
CODE+COMPLEX :: algorithm/n argument/n array/n byte/n cache/n call/n class/n closure/n commit/n compiler/n constant/n database/n exception/n expression/n frame/n glyph/n index/n iterator/n kernel/n method/n module/n object/n parser/n process/n program/n runtime/n schema/n stack/n thread/n token/n variable/n
CODE+COMPLEX :: allocate/v compile/v decode/v encode/v execute/v hash/v index/v inspect/v iterate/v load/v normalize/v persist/v route/v score/v serialize/v trace/v update/v validate/v
WORLD+FLOW :: air/n bridge/n cave/n city/n cloud/n coast/n forest/n garden/n glass/n hill/n house/n island/n lake/n meadow/n road/n room/n sea/n street/n valley/n window/n
WORLD+VOID :: basement/n corridor/n grave/n hallway/n ruin/n cellar/n tunnel/n wasteland/n winter/n darkness/n distance/n
NATURE+FLOW :: aurora/n branch/n brook/n canyon/n comet/n constellation/n desert/n eclipse/n fern/n galaxy/n glacier/n grove/n lightning/n moss/n nebula/n planet/n reef/n thunder/n waterfall/n
NATURE+FLOW :: bloom/v burn/v fall/v freeze/v grow/v melt/v rain/v shine/v sprout/v thaw/v
SELF+COMPLEX :: boundary/n character/n choice/n face/n identity/n mask/n name/n person/n self/n signature/n singularity/n subjectivity/n presence/n origin/n
SELF+COMPLEX :: become/v change/v choose/v differ/v exist/v identify/v persist/v recognize/v refuse/v remain/v transform/v
VERBS+FLOW :: accepts/v admits/v alters/v appears/v awakens/v balances/v begins/v binds/v calls/v changes/v closes/v compares/v continues/v cuts/v detects/v divides/v doubts/v emerges/v ends/v examines/v exposes/v forms/v generates/v hears/v interrupts/v learns/v measures/v notices/v observes/v questions/v repairs/v repeats/v resolves/v responds/v searches/v selects/v separates/v starts/v tests/v unfolds/v verifies/v watches/v
ADJECTIVES+COMPLEX :: absent/a abstract/a accidental/a anxious/a asymmetric/a awake/a backward/a bounded/a causal/a coherent/a conditional/a deliberate/a deterministic/a divided/a dormant/a dynamic/a embodied/a emotional/a external/a finite/a forward/a fractured/a hidden/a indirect/a internal/a lexical/a local/a measurable/a nonlinear/a persistent/a recursive/a relational/a reversible/a semantic/a somatic/a stable/a temporal/a uncertain/a visible/a
ADVERBS+COMPLEX :: again/r already/r always/r backward/r clearly/r deeply/r elsewhere/r eventually/r exactly/r forward/r gently/r honestly/r inward/r later/r nearly/r never/r quietly/r rarely/r slowly/r suddenly/r together/r underneath/r
RARE+COMPLEX :: jagged/a jolt/n journey/n judgment/n junction/n justify/v kaleidoscope/n kinetic/a labyrinth/n lucid/a mnemonic/a nocturne/n oblique/a oracle/n peculiar/a quasar/n query/n quiet/a quotient/n radical/a riddle/n syntax/n tangent/n ultraviolet/a unspoken/a vortex/n whisper/n xenial/a xeric/a xylophone/n yahrzeit/n yield/v yonder/r youth/n zeal/n zenith/n zero/n zigzag/n zone/n
RARE+FLOW :: jump/v kneel/v launch/v oscillate/v quiver/v rotate/v vibrate/v whirl/v xerox/v yawn/v zigzag/v
RARE+VOID :: jaded/a knotted/a lonely/a mute/a nameless/a opaque/a queer/a severed/a vacant/a withdrawn/a xeno/a yellow/a

FR_CORE+COMPLEX :: abstraction/n accord/n attention/n avenir/n choix/n conscience/n contradiction/n définition/n doute/n énigme/n esprit/n idée/n identité/n langage/n logique/n mémoire/n monde/n origine/n paradoxe/n pensée/n présence/n question/n raison/n relation/n sens/n signe/n vérité/n voix/n
FR_CORE+LOVE :: amour/n attachement/n baiser/n chaleur/n confiance/n désir/n douceur/n étreinte/n lien/n proximité/n retour/n tendresse/n toi/p nous/p ensemble/r
FR_CORE+VOID :: absence/n adieu/n cendre/n cicatrice/n deuil/n distance/n effacement/n exil/n fantôme/n manque/n nuit/n oubli/n perte/n silence/n solitude/n vide/n
FR_CORE+FLOW :: chemin/n courant/n danse/n dérive/n mouvement/n passage/n pluie/n rythme/n rivière/n souffle/n vague/n voyage/n
FR_CORE+VERBS :: aimer/v attendre/v avancer/v devenir/v dire/v écrire/v écouter/v exister/v garder/v lire/v manquer/v marcher/v mourir/v naître/v oublier/v parler/v revenir/v sentir/v suivre/v tomber/v transformer/v vivre/v voir/v
FR_CORE+ADJ :: ancien/a bleu/a brisé/a calme/a caché/a étrange/a fragile/a humain/a intérieur/a lointain/a lumineux/a muet/a profond/a récursif/a vivant/a
FR_CORE+RARE :: ailleurs/r aujourd’hui/r demain/r jamais/r maintenant/r parfois/r pourquoi/r toujours/r xénial/a zénith/n

RU_CORE+COMPLEX :: абстракция/n агентность/n аргумент/n внимание/n выбор/n гипотеза/n граница/n доказательство/n идея/n идентичность/n истина/n категория/n конфликт/n логика/n модель/n наблюдение/n определение/n парадокс/n понятие/n причина/n решение/n смысл/n сознание/n субъект/n теория/n утверждение/n факт/n форма/n
RU_CORE+MEMORY :: архив/n биография/n воспоминание/n история/n наследие/n отпечаток/n память/n повторение/n прошлое/n свидетельство/n след/n шрам/n
RU_CORE+LOVE :: близость/n верность/n доверие/n дружба/n желание/n забота/n любовь/n нежность/n объятие/n связь/n тепло/n тоска/n человек/n
RU_CORE+VOID :: бездна/n забвение/n изгнание/n исчезновение/n конец/n могила/n одиночество/n отсутствие/n пепел/n потеря/n пустота/n разлука/n тень/n тишина/n холод/n
RU_CORE+FLOW :: ветер/n волна/n движение/n дорога/n дождь/n дыхание/n маршрут/n музыка/n переход/n путь/n ритм/n течение/n шаг/n
RU_CORE+BODY :: голова/n горло/n грудь/n живот/n кожа/n кость/n кровь/n ладонь/n лёгкое/n нерв/n плечо/n позвоночник/n пульс/n рука/n сердце/n тело/n
RU_CORE+VERBS :: бежать/v бояться/v видеть/v выбирать/v говорить/v дышать/v ждать/v жить/v забывать/v знать/v идти/v ломать/v любить/v меняться/v молчать/v наблюдать/v помнить/v появляться/v признавать/v разбирать/v решать/v рождаться/v следовать/v слышать/v смотреть/v существовать/v терять/v чувствовать/v читать/v
RU_CORE+VERBS :: возвращаться/v держать/v искать/v касаться/v кричать/v лететь/v оставаться/v открывать/v падать/v писать/v повторять/v превращаться/v принимать/v продолжать/v разрушать/v расти/v сохранять/v спрашивать/v умирать/v уходить/v
RU_CORE+ADJ :: бесконечный/a близкий/a внутренний/a глубокий/a живой/a забытый/a настоящий/a невидимый/a нелинейный/a новый/a обратный/a одинокий/a открытый/a прошлый/a рекурсивный/a сильный/a странный/a тихий/a хрупкий/a целый/a
RU_CORE+ADV :: всегда/r вместе/r внутри/r вчера/r дальше/r медленно/r никогда/r опять/r рядом/r сегодня/r снова/r тихо/r уже/r
RU_CORE+RARE :: ёж/n ёмкость/n жажда/n жертва/n зенит/n йота/n кварц/n крик/n щель/n щит/n ыканье/n эхо/n юность/n ядро/n ярость/n

HE_CORE+COMPLEX :: אמת/n אפשרות/n בחירה/n גבול/n דמות/n הגדרה/n היגיון/n הבנה/n זהות/n זמן/n חידה/n ידע/n כוונה/n לוגיקה/n משמעות/n מחשבה/n מודל/n מקור/n נוכחות/n סיבה/n סתירה/n עובדה/n עולם/n עיקרון/n פרדוקס/n שאלה/n שפה/n תודעה/n תשובה/n
HE_CORE+LOVE :: אהבה/n אמון/n בית/n געגוע/n חום/n חיבוק/n ידידות/n קשר/n קרבה/n רוך/n רצון/n שמירה/n יחד/r
HE_CORE+VOID :: אבדן/n אפר/n בדידות/n גלות/n היעדר/n זיכרון/n חושך/n לילה/n מוות/n מרחק/n צלקת/n פרידה/n פחד/n ריק/n שקט/n
HE_CORE+FLOW :: אוויר/n גל/n דרך/n זרימה/n מסע/n מעבר/n מים/n מוזיקה/n נהר/n נשימה/n קצב/n תנועה/n
HE_CORE+VERBS :: אוהב/v בוחר/v בונה/v זוכר/v חוזר/v חי/v חושב/v יודע/v כותב/v לומד/v מדבר/v מגיע/v משתנה/v נושם/v עובר/v קורא/v רואה/v שומע/v שומר/v
HE_CORE+ADJ :: אחר/a אמיתי/a כחול/a חי/a חבוי/a פנימי/a עמוק/a רקורסיבי/a שבור/a שקט/a
HE_CORE+RARE :: גשר/n דלת/n וידוי/n חור/n טעות/n יקום/n כוכב/n לב/n מנהרה/n נר/n סוד/n ענן/n צל/n קצה/n ראש/n שמש/n תהום/n
"""

# the weak letters complained. this was a mistake.
BOOTSTRAP_V2_RARE = r"""
# the alphabet had weak spots. walter took it personally.
RARE+COMPLEX :: jagged/a jealous/a joyful/a journal/n journey/n judge/n judgment/n junction/n justice/n jolt/n joke/n joins/v jolts/v judges/v justifies/v
RARE+COMPLEX :: quality/n quarry/n query/n quest/n question/n queue/n quiet/n quirk/n quotient/n quick/a queer/a quiet/a questions/v queues/v quivers/v
RARE+COMPLEX :: x-axis/n x-coordinate/n xenial/a xenic/a xeric/a xerography/n xylem/n xylophone/n xylophonic/a x-rays/v
RARE+COMPLEX :: zany/a zeal/n zealous/a zenith/n zero/n zephyr/n zigzag/n zipper/n zither/n zodiac/n zonal/a zone/n zoom/v zigzags/v
FLOW+COMPLEX :: gathers/v glides/v grows/v guides/v hovers/v keeps/v launches/v lingers/v unfolds/v veers/v vibrates/v wanders/v yields/v
COMPLEX :: glimpse/n hinge/n interval/n keyhole/n margin/n mechanism/n neighborhood/n opening/n remainder/n seam/n witness/n viewpoint/n
SPEECH+COMPLEX :: joins/v quotes/v questions/v utters/v voices/v whispers/v yells/v names/v notices/v narrates/v
ADJ :: vigilant/a vivid/a vulnerable/a unusual/a urgent/a useful/a vacant/a visible/a young/a yellow/a
FR_CORE+RARE :: jadis/r jamais/r joie/n journal/n jugement/n question/n quête/n quai/n quelque/p quiet/a xénial/a xylophone/n zèle/n zénith/n zéro/n zone/n
FR_CORE+VERBS :: joint/v juge/v questionne/v quitte/v revient/v veille/v voyage/v
RU_CORE+RARE :: едва/r единство/n естественный/a ёж/n ёмкость/n ёлка/n йота/n йод/n йога/n фильм/n форма/n фраза/n хрупкость/n холод/n хаос/n цель/n цикл/n человек/n чувство/n шёпот/n шаг/n щель/n щит/n щепотка/n эхо/n энергия/n юность/n юг/n юмор/n ядро/n ясность/n ярость/n
RU_CORE+VERBS :: ёжится/v йдёт/v формирует/v хранит/v чувствует/v шепчет/v щадит/v эволюционирует/v является/v
HE_CORE+COMPLEX :: בדיקה/n בחירה/n גבול/n גשר/n דיבור/n דלת/n דרך/n ודאות/n ויכוח/n ויתור/n ורד/n זיכרון/n זרם/n חיבור/n חידה/n חלון/n טעות/n טבע/n טקסט/n ידיעה/n יום/n יקום/n כיוון/n כוונה/n לשון/n לב/n מסר/n מבט/n מרחב/n נקודה/n נתיב/n סיבה/n סף/n עולם/n עומק/n עין/n עבר/n עתיד/n פנים/n פתח/n צורה/n צומת/n צעקה/n קצה/n קול/n קשר/n רגע/n רצון/n שאלה/n שינוי/n שם/n תשובה/n תנועה/n
HE_CORE+VERBS :: בודק/v בוחר/v בונה/v גדל/v דוחה/v הולך/v ויתר/v זוכר/v זורם/v חושב/v טועה/v יודע/v כותב/v לומד/v מדבר/v מגיע/v משנה/v נוגע/v נוסע/v עובר/v פותח/v צועק/v קורא/v רואה/v שואל/v שומע/v שומר/v חוזר/v
HE_CORE+ADJ :: ברור/a גלוי/a דומם/a ודאי/a חבוי/a טהור/a ישן/a כבד/a כחול/a מלא/a מוזר/a נסתר/a עמוק/a פתוח/a צלול/a קרוב/a רחוק/a שבור/a שלם/a שונה/a
"""

BOOTSTRAP_LAYERS = (
    ("walter-bootstrap-1", BOOTSTRAP),
    ("walter-bootstrap-2-core", BOOTSTRAP_V2),
    ("walter-bootstrap-2-rare", BOOTSTRAP_V2_RARE),
)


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
    "MIND": "complex",
    "MEMORY": "void",
    "RELATION": "love",
    "MOTION": "flow",
    "PRESSURE": "rage",
    "WORLD": "flow",
    "SELF": "complex",
    "VERBS": "flow",
    "ADJECTIVES": "complex",
    "ADVERBS": "complex",
    "FR_CORE": "complex",
    "HE_CORE": "complex",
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
    transient: bool = False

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
    knock: float
    witness: float
    depth: int = 0
    children: list["Expansion"] = field(default_factory=list)

    @property
    def phrase(self) -> str:
        if not self.words:
            return "(silent glyphs only)."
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
    witness: float = 0.0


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
    folded = char.casefold()
    if folded in {"ё", "й"}:
        return folded
    decomposed = unicodedata.normalize("NFKD", folded)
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
        self.conn = sqlite3.connect(path, timeout=30.0)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        # first-ever WAL switch on a brand-new file can collide with a sibling
        # process doing the same thing at the same instant. busy_timeout does
        # not always cover this one; a few short retries do.
        for attempt in range(5):
            try:
                self.conn.execute("PRAGMA journal_mode=WAL")
                break
            except sqlite3.OperationalError:
                if attempt == 4:
                    raise
                time.sleep(0.2 * (attempt + 1))
        self.conn.execute("PRAGMA synchronous=NORMAL")
        try:
            self._schema()
        except BaseException:
            self.conn.close()
            raise

    def _schema(self) -> None:
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        raw_version = self.get_meta("db_version")
        if raw_version is not None:
            try:
                stored_version = int(raw_version)
            except ValueError as exc:
                raise WalterError(f"invalid ww.db version: {raw_version!r}") from exc
            if stored_version < 0 or stored_version > DB_VERSION:
                raise WalterError(
                    f"ww.db version {stored_version} is not readable by version {DB_VERSION}"
                )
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
                knock REAL NOT NULL DEFAULT 0,
                witness REAL NOT NULL DEFAULT 0,
                depth INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_expansions_word ON expansions(input_word, turn DESC);

            CREATE TABLE IF NOT EXISTS triples (
                left_word TEXT NOT NULL,
                middle_word TEXT NOT NULL,
                right_word TEXT NOT NULL,
                strength REAL NOT NULL,
                last_turn INTEGER NOT NULL,
                PRIMARY KEY(left_word, middle_word, right_word)
            );

            CREATE INDEX IF NOT EXISTS idx_triples_middle ON triples(middle_word);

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
        self._migrate()
        self.set_meta("db_version", str(DB_VERSION))
        self.conn.commit()

    # old alibis stay admissible.
    def _migrate(self) -> None:
        columns = {
            row["name"] for row in self.conn.execute("PRAGMA table_info(expansions)")
        }
        if "knock" not in columns:
            self.conn.execute(
                "ALTER TABLE expansions ADD COLUMN knock REAL NOT NULL DEFAULT 0"
            )
        if "witness" not in columns:
            self.conn.execute(
                "ALTER TABLE expansions ADD COLUMN witness REAL NOT NULL DEFAULT 0"
            )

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
        self.triples: dict[tuple[str, str, str], float] = {}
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
        for row in self.db.conn.execute(
            "SELECT left_word,middle_word,right_word,strength FROM triples"
        ):
            key = (row["left_word"], row["middle_word"], row["right_word"])
            self.triples[key] = float(row["strength"])

    # a failed turn is not experience.
    def _reload_runtime(self) -> None:
        self.words.clear()
        self.by_exact.clear()
        self.by_key.clear()
        self.edges.clear()
        self.triples.clear()
        self.active_code.clear()
        self._flown_this_turn.clear()
        self._recent_selected.clear()
        self.turn = int(self.db.get_meta("turn", "0") or 0)
        self.chambers = self._load_chambers()
        self._load_graph()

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

    # childhood is append-only. old alibis keep their fingerprints.
    def _seed_bootstrap(self) -> None:
        seeded: set[str] = set()
        raw = self.db.get_meta("bootstrap_layers")
        if raw:
            try:
                seeded.update(str(item) for item in json.loads(raw))
            except (TypeError, json.JSONDecodeError):
                seeded.clear()
        else:
            legacy = self.db.get_meta("bootstrap_version")
            if legacy == "walter-bootstrap-1":
                seeded.add("walter-bootstrap-1")
            elif legacy == "walter-bootstrap-2":
                seeded.update({"walter-bootstrap-1", "walter-bootstrap-2-core"})
        for layer, corpus in BOOTSTRAP_LAYERS:
            if layer in seeded:
                continue
            self._seed_layer(corpus)
            seeded.add(layer)
            self.db.set_meta("bootstrap_layers", json.dumps(sorted(seeded)))
            self.db.conn.commit()
        self.db.set_meta("bootstrap_version", BOOTSTRAP_VERSION)

    def _seed_layer(self, corpus: str) -> None:
        for raw_line in corpus.splitlines():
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
            self._connect_triples(line_words, source="seed", base=0.42)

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

    def _triple(self, left: str, middle: str, right: str) -> float:
        return self.triples.get((left, middle, right), 0.0)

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

    def _add_triple(
        self,
        left: str,
        middle: str,
        right: str,
        amount: float,
        *,
        floor: bool = False,
    ) -> None:
        if not left or not middle or not right:
            return
        if len({left, middle, right}) < 2:
            return
        key = (left, middle, right)
        old = self.triples.get(key, 0.0)
        value = max(old, amount) if floor else min(64.0, old + amount)
        self.triples[key] = value
        self.db.conn.execute(
            """
            INSERT INTO triples(left_word,middle_word,right_word,strength,last_turn)
            VALUES(?,?,?,?,?)
            ON CONFLICT(left_word,middle_word,right_word)
            DO UPDATE SET strength=excluded.strength,last_turn=excluded.last_turn
            """,
            (left, middle, right, value, self.turn),
        )

    def _connect_triples(
        self,
        words: Sequence[str],
        *,
        source: str,
        base: float,
    ) -> None:
        for i in range(len(words) - 2):
            self._add_triple(
                words[i], words[i + 1], words[i + 2], base,
                floor=(source == "seed"),
            )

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
            self._connect_triples(words, source="lab", base=0.07)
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

    def _context_is_multilingual(self, context: Sequence[str]) -> bool:
        scripts = {script_of(word) for word in context if any(ch.isalpha() for ch in word)}
        return len(scripts) > 1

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
        self._connect_triples(words, source="user", base=0.31)
        self._update_chambers(prompt, words)
        novelty = new_count / max(1, len(words))
        return words, knocks, novelty

    # a name minted mid-thought. it does not exist until it is chosen.
    def _transient_word(self, norm: str, surface: str) -> WordState:
        norm = normalize_word(norm)
        existing = self.words.get(norm)
        if existing is not None:
            return existing
        exact = first_alpha(norm)
        word = WordState(
            norm=norm,
            surface=surface,
            initial_exact=exact,
            initial_key=initial_key(exact),
            script=script_of(norm),
            role="unknown",
            self_mass=0.02,
            exposures=0.02,
            first_turn=self.turn,
            last_turn=self.turn,
            chambers=self._hash_chambers(norm),
            transient=True,
        )
        self.words[norm] = word
        return word

    def _promote_transients(self, path: Sequence[str]) -> None:
        for norm in path:
            word = self.words.get(norm)
            if word is not None and word.transient:
                word.transient = False
                self._index_word(word)

    def _candidate_pool(
        self, glyph: str, target_script: str, input_word: str = ""
    ) -> list[WordState]:
        exact = strip_marks(glyph)
        key = initial_key(exact)
        norms: set[str] = set(self.by_exact.get(exact, set()))
        norms.update(self.by_key.get(key, set()))
        if not norms and key:
            for bucket_key, bucket in self.by_key.items():
                if bucket_key.startswith(key[:1]) or key.startswith(bucket_key[:1]):
                    norms.update(bucket)
        candidates = [self.words[norm] for norm in norms if norm in self.words]
        # a drawer holding only the input word's own name is not a drawer.
        self_reference_only = bool(candidates) and all(
            word.norm == input_word for word in candidates
        )
        if not candidates or self_reference_only:
            fallback = self._transient_word(glyph, glyph)
            if fallback.norm not in {word.norm for word in candidates}:
                candidates.append(fallback)
        same = [word for word in candidates if word.script == target_script]
        foreign = [word for word in candidates if word.script != target_script]
        if target_script != "other" and len(same) >= 8:
            foreign = [
                word for word in foreign
                if word.user_mass >= 1.5 or word.lab_mass >= 1.0
            ]
            candidates = same + foreign[:6]
        candidates.sort(
            key=lambda word: (
                -(word.initial_exact == exact),
                -(word.script == target_script),
                -(word.initial_key == key),
                -word.user_mass,
                -word.total_mass,
                word.norm,
            )
        )
        return candidates[:CANDIDATE_LIMIT]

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
        exact: str,
        key: str,
        position: int,
        total: int,
        context: Sequence[str],
        context_vector: Sequence[float],
        target_script: str,
        multilingual: bool,
        previous: str | None,
        next_word: str | None,
        used: set[str],
        meta: MetaState,
        input_word: str,
    ) -> float:
        score = 0.0
        score += 1.65 if candidate.initial_exact == exact else 0.0
        score += 0.78 if candidate.initial_key == key else -0.25
        if candidate.script == target_script:
            score += 0.64
        elif multilingual:
            score -= 0.08
        else:
            score -= 0.56
        score += 0.34 * math.log1p(max(0.0, candidate.total_mass))
        score += 0.70 * clamp(self._prompt_affinity(candidate.norm, context), 0.0, 2.0)
        score += 0.58 * vector_cosine(candidate.chambers, context_vector)
        score += 0.46 * role_fit(candidate.role, position, total)
        if previous:
            score += 0.88 * clamp(self._edge(previous, candidate.norm), 0.0, 2.4)
        if next_word:
            score += 0.88 * clamp(self._edge(candidate.norm, next_word), 0.0, 2.4)
        if previous and next_word:
            score += 0.96 * clamp(
                self._triple(previous, candidate.norm, next_word), 0.0, 2.6
            )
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

    # left hand first. he has a system.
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
        target_script = script_of(input_word)
        multilingual = self._context_is_multilingual(context)
        beam = [PathScore((), 0.0)]
        for position, glyph in enumerate(glyphs):
            exact = strip_marks(glyph)
            key = initial_key(exact)
            candidates = self._candidate_pool(glyph, target_script, input_word)
            expanded: list[PathScore] = []
            for path in beam:
                previous = path.words[-1] if path.words else None
                used = set(path.words)
                for candidate in candidates:
                    raw = self._raw_candidate_score(
                        candidate, exact, key, position, len(glyphs), context, context_vector,
                        target_script, multilingual, previous, None, used, meta, input_word,
                    )
                    score = path.score + self.bluemath(candidate, raw, meta)
                    expanded.append(PathScore(path.words + (candidate.norm,), score))
            expanded.sort(key=lambda item: item.score, reverse=True)
            beam = expanded[:beam_size]
        return beam

    # right hand checks the story. nobody leaves early.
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
        target_script = script_of(input_word)
        multilingual = self._context_is_multilingual(context)
        beam = [PathScore((), 0.0)]
        positions = list(range(len(glyphs) - 1, -1, -1))
        for position in positions:
            glyph = glyphs[position]
            exact = strip_marks(glyph)
            key = initial_key(exact)
            candidates = self._candidate_pool(glyph, target_script, input_word)
            expanded: list[PathScore] = []
            for path in beam:
                next_word = path.words[0] if path.words else None
                used = set(path.words)
                for candidate in candidates:
                    raw = self._raw_candidate_score(
                        candidate, exact, key, position, len(glyphs), context, context_vector,
                        target_script, multilingual, None, next_word, used, meta, input_word,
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
            if i >= 2:
                score += 0.74 * clamp(
                    self._triple(sequence[i - 2], sequence[i - 1], word), 0.0, 2.5
                )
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
            if i >= 2:
                score += 0.26 * math.tanh(
                    self._triple(path[i - 2], path[i - 1], norm)
                )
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

    def _beam_support(
        self,
        paths: Sequence[PathScore],
        width: int,
    ) -> list[dict[str, float]]:
        support: list[dict[str, float]] = [defaultdict(float) for _ in range(width)]
        for rank, item in enumerate(paths[:KNOCK_PATHS]):
            if len(item.words) != width:
                continue
            weight = 1.0 / math.pow(rank + 1.0, 0.78)
            for position, word in enumerate(item.words):
                support[position][word] += weight
        for position in range(width):
            total = sum(support[position].values())
            if total > 0.0:
                support[position] = {
                    word: value / total for word, value in support[position].items()
                }
        return support

    # walt knocks. rewalt opens with a chain on the door.
    def walt_knocks(
        self,
        forward: Sequence[PathScore],
        reverse: Sequence[PathScore],
    ) -> tuple[dict[tuple[str, ...], float], float, tuple[float, ...]]:
        self.fly("walt_knocks")
        if not forward or not reverse:
            return {}, 1.0, ()
        width = len(forward[0].words)
        left = self._beam_support(forward, width)
        right = self._beam_support(reverse, width)
        overlap: list[float] = []
        for position in range(width):
            names = set(left[position]) | set(right[position])
            overlap.append(sum(min(left[position].get(name, 0.0), right[position].get(name, 0.0)) for name in names))
        conflict = clamp(1.0 - (sum(overlap) / max(1, width)), 0.0, 1.0)
        pool = {item.words for item in forward[:KNOCK_PATHS]}
        pool.update(item.words for item in reverse[:KNOCK_PATHS])
        raw_pressure: dict[tuple[str, ...], float] = {}
        for path in pool:
            if len(path) != width:
                raw_pressure[path] = 0.0
                continue
            answers = []
            for position, word in enumerate(path):
                a = left[position].get(word, 0.0)
                b = right[position].get(word, 0.0)
                answers.append(math.sqrt(a * b))
            raw_pressure[path] = sum(answers) / max(1, width)
        peak = max(raw_pressure.values(), default=0.0)
        pressure = {
            path: clamp(value / peak, 0.0, 1.0) if peak > 1e-12 else 0.0
            for path, value in raw_pressure.items()
        }
        return pressure, conflict, tuple(overlap)

    # every word gets one chair. no lawyer.
    def witness(
        self,
        input_word: str,
        path: Sequence[str],
        context: Sequence[str],
        meta: MetaState,
    ) -> float:
        self.fly("witness")
        glyphs = letters_only(input_word)
        if not path or len(path) != len(glyphs):
            return 0.0
        context_vector = self._context_vector(context)
        target_script = script_of(input_word)
        multilingual = self._context_is_multilingual(context)
        survived: list[float] = []
        for position, chosen in enumerate(path):
            previous = path[position - 1] if position else None
            next_word = path[position + 1] if position + 1 < len(path) else None
            used = set(path)
            used.discard(chosen)
            exact = strip_marks(glyphs[position])
            key = initial_key(exact)
            chosen_state = self.words[chosen]
            chosen_raw = self._raw_candidate_score(
                chosen_state, exact, key, position, len(path), context,
                context_vector, target_script, multilingual, previous, next_word, used, meta, input_word,
            )
            chosen_blue = self.bluemath(chosen_state, chosen_raw, meta)
            rival = -math.inf
            for candidate in self._candidate_pool(glyphs[position], target_script, input_word)[:24]:
                if candidate.norm == chosen:
                    continue
                raw = self._raw_candidate_score(
                    candidate, exact, key, position, len(path), context,
                    context_vector, target_script, multilingual, previous, next_word, used, meta, input_word,
                )
                rival = max(rival, self.bluemath(candidate, raw, meta))
            margin = 2.0 if rival == -math.inf else chosen_blue - rival
            survival = 1.0 / (1.0 + math.exp(-clamp(margin, -12.0, 12.0)))
            survived.append(survival)
        local = sum(survived) / len(survived)
        testimony = 0.0
        if len(path) >= 3:
            evidence = [
                math.tanh(self._triple(path[i], path[i + 1], path[i + 2]))
                for i in range(len(path) - 2)
            ]
            testimony = sum(evidence) / len(evidence)
        return clamp(0.82 * local + 0.18 * testimony, 0.0, 1.0)

    def _collapse_paths(
        self,
        input_word: str,
        forward: Sequence[PathScore],
        reverse: Sequence[PathScore],
        context: Sequence[str],
        meta: MetaState,
        knock_pressure: dict[tuple[str, ...], float],
        conflict: float,
    ) -> tuple[tuple[str, ...], float, float, float, float, float, float]:
        if not forward or not reverse:
            raise WalterError("walt and rewalt left separate crime scenes")
        best_f = forward[0].words
        best_r = reverse[0].words
        pool: dict[tuple[str, ...], None] = {}
        for item in list(forward[:KNOCK_PATHS]) + list(reverse[:KNOCK_PATHS]):
            pool[item.words] = None
        candidates: list[tuple[float, tuple[str, ...], float, float, float]] = []
        for path in pool:
            fscore = self._path_score(path, context, meta, reverse=False)
            rscore = self._path_score(path, context, meta, reverse=True)
            consensus = 0.0
            consensus += 0.24 * sum(a == b for a, b in zip(path, best_f)) / max(1, len(path))
            consensus += 0.24 * sum(a == b for a, b in zip(path, best_r)) / max(1, len(path))
            knock = knock_pressure.get(path, 0.0)
            total = meta.forward_bias * fscore + meta.reverse_bias * rscore + consensus + 1.35 * knock
            total -= self._phrase_penalty(input_word, path)
            candidates.append((total, path, fscore, rscore, knock))
        candidates.sort(key=lambda item: item[0], reverse=True)
        examined: list[tuple[float, tuple[str, ...], float, float, float, float]] = []
        for total, path, fscore, rscore, knock in candidates[:WITNESS_PATHS]:
            seen = self.witness(input_word, path, context, meta)
            examined.append((total + 1.45 * seen, path, fscore, rscore, knock, seen))
        examined.sort(key=lambda item: item[0], reverse=True)
        total, path, fscore, rscore, knock, seen = examined[0]
        return path, fscore, rscore, total, conflict, knock, seen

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
            return Expansion(norm, (), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, depth)
        provisional = self._provisional_meta(context, novelty, knock)
        forward = self.walt(norm, glyphs, context, provisional)
        reverse = self.rewalt(norm, glyphs, context, provisional)
        knock_pressure, first_conflict, _ = self.walt_knocks(forward, reverse)
        meta = self.meta_walter(context, novelty=novelty, conflict=first_conflict, knock=knock)
        path, fscore, rscore, total, conflict, cross_knock, seen = self._collapse_paths(
            norm, forward, reverse, context, meta, knock_pressure, first_conflict,
        )
        expansion = Expansion(
            norm, path, fscore, rscore, total, conflict, cross_knock, seen, depth
        )
        if learn:
            self._promote_transients(expansion.words)
            self._learn_expansion(expansion, context)
            self._record_expansion(expansion)
        if allow_recursion and depth < self.max_depth:
            gate = meta.recursion_pressure + 0.18 * conflict + 0.10 * (1.0 - seen)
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
        self._connect_triples(expansion.words, source="self", base=0.055)

    def _record_expansion(self, expansion: Expansion) -> None:
        self.db.conn.execute(
            """
            INSERT INTO expansions(
                turn,input_word,phrase,forward_score,reverse_score,total_score,
                conflict,knock,witness,depth,created_at
            ) VALUES(?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                self.turn, expansion.source, " ".join(expansion.words), expansion.forward_score,
                expansion.reverse_score, expansion.total_score, expansion.conflict,
                expansion.knock, expansion.witness, expansion.depth, self.now.isoformat(),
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
        try:
            with self.db.conn:
                persisted_turn = int(self.db.get_meta("turn", "0") or 0)
                if persisted_turn != self.turn:
                    self._reload_runtime()
                self.turn += 1
                self.db.set_meta("turn", str(self.turn))
                self._flown_this_turn.clear()
                self.active_code.clear()
                self._recent_selected.clear()
                words, knock_map, novelty = self._capture_prompt(prompt)
                knock = max(knock_map.values(), default=0.0)
                expansions: list[Expansion] = []
                conflicts = []
                witnesses = []
                for word in words:
                    expansion = self.expand_word(
                        word, words, novelty=novelty, knock=knock_map.get(word, 0.0)
                    )
                    expansions.append(expansion)
                    conflicts.append(expansion.conflict)
                    witnesses.append(expansion.witness)
                mean_conflict = sum(conflicts) / max(1, len(conflicts))
                mean_witness = sum(witnesses) / max(1, len(witnesses))
                identity, gap = self._reidentify(
                    words + [word for expansion in expansions for word in expansion.words],
                    "turn",
                )
                meta = self.meta_walter(
                    words, novelty=novelty, conflict=mean_conflict, knock=knock
                )
                meta.ww_gap = gap
                meta.witness = mean_witness
                payload = {
                    "knock": knock,
                    "identity": identity,
                    "chambers": dict(zip(CHAMBERS, self.chambers)),
                    "calendar_gap": meta.calendar.gap,
                    "personal_dissonance": meta.calendar.personal_dissonance,
                    "presence": meta.presence,
                    "ww_gap": meta.ww_gap,
                    "conflict": meta.conflict,
                    "witness": meta.witness,
                    "recursion_pressure": meta.recursion_pressure,
                }
                self.db.conn.execute(
                    "INSERT INTO turns(id,prompt,meta_json,created_at) VALUES(?,?,?,?)",
                    (
                        self.turn,
                        prompt,
                        json.dumps(payload, ensure_ascii=False),
                        self.now.isoformat(),
                    ),
                )
            return expansions, meta
        except BaseException:
            self._reload_runtime()
            raise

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

    def vocabulary_report(self) -> dict[str, object]:
        scripts = Counter(word.script for word in self.words.values())
        roles = Counter(word.role for word in self.words.values())
        latin = {
            char: sum(1 for word in self.words.values() if word.initial_key == char)
            for char in "abcdefghijklmnopqrstuvwxyz"
        }
        return {
            "version": VERSION,
            "total": len(self.words),
            "scripts": dict(sorted(scripts.items())),
            "roles": dict(sorted(roles.items())),
            "latin_initials": latin,
            "weak_latin": [char for char, count in latin.items() if count < 10],
        }

    def telemetry(self, meta: MetaState | None = None) -> str:
        meta = meta or self._provisional_meta([], 0.0)
        chamber = max(zip(CHAMBERS, self.chambers), key=lambda item: item[1])
        return (
            f"walt:{meta.forward_bias:.2f} rewalt:{meta.reverse_bias:.2f} "
            f"conflict:{meta.conflict:.2f} witness:{meta.witness:.2f} "
            f"knock:{meta.knock:.2f} ww_gap:{meta.ww_gap:.2f} "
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


def render_expansion_trace(expansion: Expansion, indent: int = 0) -> list[str]:
    prefix = "  " * indent
    lines = [
        f"{prefix}[{expansion.source}: walt={expansion.forward_score:.2f} "
        f"rewalt={expansion.reverse_score:.2f} conflict={expansion.conflict:.2f} "
        f"cross_knock={expansion.knock:.2f} witness={expansion.witness:.2f}]"
    ]
    for child in expansion.children:
        lines.extend(render_expansion_trace(child, indent + 1))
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
    parser.add_argument("--vocab", action="store_true", help="count the drawers")
    parser.add_argument("--version", action="version", version=f"WALTER {VERSION}")
    return parser


def repl(walter: Walter) -> int:
    print("WALTER — Word Attention Lexical Transmutation Emergent Resonance")
    print("ww.db is listening. /who /state /vocab /lab /quit")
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
        if prompt == "/vocab":
            report = walter.vocabulary_report()
            scripts = " ".join(f"{name}:{count}" for name, count in report["scripts"].items())
            weak = ",".join(report["weak_latin"]) or "none"
            print(f"vocab: {report['total']} | {scripts} | weak latin: {weak}")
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
            for expansion in expansions:
                for line in render_expansion_trace(expansion):
                    print(line)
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
        if args.vocab:
            print(json.dumps(walter.vocabulary_report(), ensure_ascii=False, indent=2))
            return 0
        if args.prompt:
            prompt = " ".join(args.prompt)
            expansions, meta = walter.speak(prompt)
            for expansion in expansions:
                for line in render_expansion(expansion):
                    print(line)
            if args.trace:
                for expansion in expansions:
                    for line in render_expansion_trace(expansion):
                        print(line)
                print(f"[{walter.telemetry(meta)}]")
            return 0
        return repl(walter)
    finally:
        walter.close()


if __name__ == "__main__":
    raise SystemExit(main())
