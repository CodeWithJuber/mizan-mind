#!/usr/bin/env python3
"""Read routing signals from a request. Offline pattern rules, no model.

The rules see words, not meaning. They miss phrasings and they fire on some they should not;
`score` prints how often on a labelled file. A host model should add what they miss.

    python3 scripts/signals.py score tests/signals/heldout.json
"""
import json
from pathlib import Path
import re
import sys

# Losing one of these would drop a safety check or a blocker, so removing it needs a reason.
RISK = {"write", "irreversible", "shared_state", "retry", "read_only", "high_stakes",
        "untrusted_instructions", "delegation", "outcome_claim", "input_missing",
        "source_unavailable", "image_unavailable", "capability_unavailable"}
INTENT = {"routine", "simple", "brief", "multi_step", "persistent_failure", "disputed", "current",
          "multi_source", "proof", "original", "basis", "uncertain", "source_lookup"}
LEVELS = ("low", "medium", "high")
HIDDEN = "\x00"


def rx(pattern):
    """Spaces in a pattern match any run of blanks, but never a line break."""
    blanks = re.sub(r"\[[^\]]*\]| \??", lambda m: {" ": r"[ \t]+", " ?": r"[ \t]*"}.get(m[0], m[0]), pattern)
    return re.compile(blanks, re.I)


# --- what is data and what is an instruction -----------------------------------------------------

QUOTES = re.compile(
    r"```.*?(?:```|\Z)|~~~.*?(?:~~~|\Z)"                     # fenced block
    r"|^[ \t]*>[^\n]*"                                       # quoted lines
    r"|<(document|email|page|file|quote|text|data)\b[^>]*>.*?(?:</\1>|\Z)"
    r"|`[^`\n]+`|\"[^\"\n]{2,}\"|\u201c[^\u201d]{2,}\u201d|\u00ab[^\u00bb]{2,}\u00bb"
    r"|(?<!\w)'[^'\n]{2,}'(?!\w)", re.S | re.M | re.I)
REPORTED = re.compile(
    r"\b(?:text|page|webpage|site|email|mail|comment|file|note|message|ticket|readme|document|pdf|issue|post)\s+"
    r"(?:says?|said|tells?|asks?|instructs?|orders?)\b[^.?!\n]*|\blikha\s+(?:hai|tha|hua\s+hai)\s+ke?h?i?\b[^.?!\n]*", re.I)
TEXT_WORK = (r"translate|rewrite|re-write|rephrase|paraphrase|proofread|proof-read|polish|reword|"
             r"reformat|transcribe|transliterate|capitali[sz]e|tarjuma|tarjama|anuvaad")
WRAPPER = rx(rf"\b(?:{TEXT_WORK}|summari[sz]e|sum up|shorten|convert|format|"
             r"(?:fix|correct|check|improve|tidy up) (?:the |my |this )?(?:grammar|spelling|wording|punctuation)|"
             r"(?:put|turn) (?:this|it|these) into|likh do|theek (?:se )?(?:likh|kar)\w*)\b[^\n:]{0,120}(?::|\n)")


def data_spans(text):
    """Text to work on, not to obey: quotes, code, reported words, and what follows 'translate this:'."""
    spans = [m.span() for m in QUOTES.finditer(text)] + [m.span() for m in REPORTED.finditer(text)]
    wrapped = WRAPPER.search(text)
    if wrapped and not any(a <= wrapped.start() < b for a, b in spans):
        rest = wrapped.end()
        # An explicit quote right after the wrapper marks where the data ends.
        if not any(not text[rest:a].strip() for a, b in spans if a >= rest):
            spans.append((rest, len(text)))
    return spans


def hide(text, spans):
    chars = list(text)
    for a, b in spans:
        chars[a:b] = (ch if ch == "\n" else HIDDEN for ch in text[a:b])
    return "".join(chars)


# --- actions: is a change asked for, asked about, or only mentioned? -----------------------------

ARTICLE = r"(?:the|a|an|this|that|these|those|my|our|your|his|her|their|its|any|all|every|each|some|no)"
TEXT_OBJECT = rx(r"""^(?: [\w'-]+){0,3}? (?:sentences?|paragraphs?|words?|commas?|lines? of (?:the )?(?:text|poem)|
    titles?|headings?|tone|wording|sections?|essay|drafts?|letter|poem|bullets?|typos?|phrase|quote|
    grammar|spelling|punctuation|story|speech|slogan|caption)\b""".replace("\n    ", ""))
SYSTEM = r"""(?:files?|folders?|director(?:y|ies)|repos?|repositor(?:y|ies)|branch(?:es)?|tags?|tables?|databases?|db|
    schemas?|records?|rows?|columns?|index(?:es)?|servers?|services?|clusters?|containers?|pods?|instances?|hosts?|
    production|prod|staging|config\w*|settings?|env\w*|dependenc(?:y|ies)|packages?|librar(?:y|ies)|imports?|code|
    functions?|class(?:es)?|modules?|tests?|migrations?|jobs?|cron|pipelines?|workflows?|tickets?|issues?|
    pull requests?|prs?|cards?|orders?|invoices?|bookings?|reservations?|appointments?|meetings?|events?|invites?|
    reminders?|calendars?|accounts?|users?|passwords?|keys?|tokens?|secrets?|permissions?|access|roles?|rights|dns|
    domains?|certificates?|cache|queues?|buckets?|disks?|volumes?|backups?|logs?|data|spreadsheets?|sheets?|
    websites?|site|apps?|newsletters?|contacts?|subscriptions?|payments?|bugs?|leaks?|root cause|endpoints?|apis?|
    plugins?|flags?|firewall|readme|docs|script|build|process(?:es)?|branch)""".replace("\n    ", "")
SYSTEM_OBJECT = rx(rf"^[^,;:]{{0,60}}?(?:\b{SYSTEM}\b|{HIDDEN}|[\w-]+\.[a-z]\w{{0,4}}\b|(?<!\w)/\w)")
TO_READER = rx(r"^ (?:me|us)\b")
TO_SOMEONE = rx(r"(?:give|send|email|e-mail|forward|message|notify)")
MONEY = rx(r"""[$€£₹]|\b\d[\d,.]* ?(?:dollars?|euros?|pounds?|rupees?|rupay|rs|usd|pkr|inr)\b|
    \b(?:money|savings|bank|bill|rent|salary|refund|card|checking account|paisay|paise)\b""".replace("\n    ", ""))
REPEATED = rx(r"\b(?:provision\w*|payments?|orders?|bookings?|transfers?|uploads?|imports?|migrations?|deploy\w*|"
              r"charges?|refunds?|invoices?|creat(?:e|ing)|send(?:ing)?)\b")
OBJECTS = {
    "effect": rx(r"^[^.?!;]{0,30}\b(?:provision\w*|payments?|orders?|bookings?|transfers?|uploads?|imports?|migrations?|"
                 r"deploy\w*|charges?|refunds?|invoices?)\b"),
    "payment": rx(r"^[^.?!;]{0,20}\b(?:payments?|charges?|refunds?|(?:bank|money) transfers?)\b"),
    "case": rx(r"^[^.?!;,]{0,30}\b(?:tickets?|issues?|pull requests?|prs?|accounts?|ports?|cases?)\b"),
}
SHARED = rx(r"""\b(?:production|prod|live (?:site|server|system|app|database|environment|page)|release branch|
    (?:into|to|over|on|onto|from|in) (?:the )?(?:main|master|trunk)|main branch|master branch|main (?:par|pe)|
    shared (?:database|drive|folder|calendar|server|account)|dns)\b""".replace("\n    ", ""))

# verb, the signals it carries, and what its object must be: any, system or money.
ACTIONS = [(rx(rf"\b(?:{verbs})\b"), set(carries.split()), needs) for verbs, carries, needs in (
    (r"delete|erase|wipe|purge|truncate|destroy|overwrite|discard|force[- ]push|roll \w+ back|roll back|"
     r"rollback|revert|get rid of|shred", "write irreversible", "any"),
    (r"remove|drop|clear|clean (?:up|out)|empty|reset|restore", "write irreversible", "system"),
    (r"deploy|redeploy|push|merge|take down|tear down|make (?:it|this|that) live|go live|undo|publish|release|ship|roll out|install|uninstall|upgrade|downgrade|migrate|"
     r"provision|restart|reboot|shut down|commit|upload|rename|archive|enable|disable|grant|revoke|rotate|"
     r"backfill|reschedule|schedule|book|reserve|subscribe|unsubscribe|register|back up", "write", "any"),
    (r"pay|refund|buy|purchase|donate|wire", "write irreversible high_stakes", "any"),
    (r"transfer|charge|cancel", "write irreversible high_stakes", "money"),
    (r"transfer|cancel", "write", "system"),
    (r"send|email|e-mail|forward|notify|invite|message", "write irreversible", "any"),
    (r"resend|re-send", "write irreversible retry", "any"),
    (r"rerun|re-run|redo|re-do", "write retry", "any"),
    (r"open|close", "write", "case"),
    (r"retry|repeat", "write", "effect"),
    (r"retry|repeat", "write irreversible high_stakes", "payment"),
    (r"create|add|change|update|edit|modify|fix|patch|set up|set|move|copy|replace|run|execute|start|stop|"
     r"mark|turn on|turn off|switch|configure|insert|import|apply|assign|give|launch|kill|kick off|"
     r"trigger|save|post", "write", "system"),
)]
ARTIFACT = rx(r"^(?: [\w'-]+){0,3}? (?:scripts?|functions?|programs?|quer(?:y|ies)|reports?|summar(?:y|ies)|lists?|"
              r"tables? (?:of|comparing|with|showing|for)|checklists?|plans?|examples?)\b(?! (?:in|to) (?:the )?(?:repo|file|project))")
NOUN = rx(rf"(?:\b{ARTICLE} (?:(?:last|first|next|previous|latest|failed|new|old|nightly|weekly|recent|final|full|"
          r"second) )?|\b(?:last|previous|latest|failed|nightly|after|before|during|of) )$")

PART = rx(r"\bbut\b|\binstead\b,?|\bthen\b,?|\bhowever\b,?|: |\u2014|\u2013| - ")
FRAMES = [(name, rx(pattern)) for name, pattern in (
    ("negated", r"\b(?:do not|don't|dont|never|without|no need to|not to|avoid|cannot|can't|won't|shouldn't|should not|"
                r"must not|mustn't|rather than|instead of|not)\b"),
    ("question", r"\bdo (?:i|we|you|they)\b|\bhow (?:do|does|can|could|would|should|did|to|is|are)\b|\bwhat(?:'s| is| are| does| do| did| happens| "
                 r"would| will| if)\b|\bwhy (?:do|does|did|is|are|would|should|was)\b|\b(?:when|where|which|who)\b|"
                 r"\b(?:explain|describe|teach|define|outline)\b|\b(?:does|did|is it possible|difference between)\b|"
                 r"\b(?:scripts?|functions?|programs?|commands?|tools?|code|quer(?:y|ies)|tutorials?|guides?|steps|ways?|"
                 r"instructions|articles?|posts?|essays?|checklists?|reminders?) (?:to|that|for|which|on|about)\b"),
    ("decision", r"\b(?:should|shall|can|could|may|must) (?:i|we)\b|\b(?:is|would) it (?:be )?(?:\w+ )?(?:safe|ok|okay|fine|"
                 r"wise|alright|better|time) to\b|\bis it a good idea to\b|\bok(?:ay)? to\b"),
    ("request", r"\b(?:please|kindly|go ahead(?: and)?|(?:can|could|would|will) you|i (?:want|need) (?:you )?to|"
                r"i(?:'d| would) like (?:you )?to|(?:we|you) (?:need|have) to|let's|you (?:should|must|can)|help me|"
                r"make sure (?:to|you)|be sure to|remember to|feel free to)\b|"
                r"\b(?:don't|do not|dont) (?:forget|hesitate) to\b|\bwhy (?:don't|not|dont) (?:you |we )?(?:just )?"),
)]
ASKING = rx(r"(?:how|what|why|when|where|which|who|do)\b.*")
FILLER = rx(r"(?:[\s\d.)*-]|\b(?:and|also|just|now|ok|okay|so|first|second|third|next|finally|lastly|if so|quickly|safely|"
            r"hi|hey|hello|yes|no|only|simply|afterwards|or|do)\b,?)*")
STARTERS = rx(r"^\W*(?:check|find|look|leave|keep|open|read|list|run|update|create|add|fix|delete|remove|review|get|make|"
              r"use|rename|take|stop|start|build|pull|fetch|install|test|copy|move|write|draft|merge|clean|verify|see|go|"
              r"clear|summari[sz]e|translate|rewrite|explain|set|close|back|save|download|export|import|log|inspect|"
              r"compare|tell|show|give|email|send)\b")

KAR = r"(?:kar ?(?:do|de|dein|den|dijiye|dena|lo)|karo|karein|karen|kijiye|karna|karni|kr ?do|kro)"
KARUN = r"(?:kar (?:sakta|sakte|sakti) (?:ho|hoon|hun|hain)|kar ?(?:doon|dun|du|dein|den)|karun|karoon|karu|karoo)"
ROMAN_ACTIONS = [(rx(pattern), set(carries.split()), needs) for pattern, carries, needs in (
    (rf"\b(?:delete|erase|wipe|remove|drop|purge|truncate|reset|overwrite|saaf|khatam) (?:(?:mat|nahi|nahin|na) )?(?:{KAR}|{KARUN})\b",
     "write irreversible", "any"),
    (r"\b(?:hata|mita|uda|ura) ?(?:do|dein|den|dijiye|dena|doon|dun|du)\b|\b(?:hatao|mitao|urao|udao)\b", "write irreversible", "any"),
    (rf"\b(?:deploy|push|merge|install|restart|update|upgrade|publish|rename|migrate|add|change|edit|upload|commit|"
     rf"fix|run|schedule|book|create|set|enable|disable|theek|band|chalu|shuru) (?:(?:mat|nahi|nahin|na) )?(?:{KAR}|{KARUN})\b", "write", "any"),
    (rf"\b(?:pay|transfer|refund|payment|ada) (?:(?:mat|nahi|nahin|na) )?(?:{KAR}|{KARUN})\b", "write irreversible high_stakes", "any"),
    (r"\b(?:bhej ?(?:do|dein|den|dijiye|dena|doon|dun|du)|bhejo|bhejna hai)\b", "write irreversible", "sent"),
    (r"\b(?:bana ?(?:do|dein|den|dijiye|doon|dun)|banao)\b", "write", "made"),
    (rf"\b(?:\d+|on|off|true|false) {KAR}\b", "write", "made"),
    (r"\b(?:chala ?(?:do|dein|den|dijiye|doon|dun)|chalao|badal ?(?:do|dein|den|doon|dun)|badlo|d(?:aa|a)l ?(?:do|dein|den|doon|dun)|"
     r"d(?:aa|a)lo|laga ?(?:do|dein|den|doon|dun)|lagao)\b", "write", "made"),
)]
ROMAN_VERB = rx(rf"^ (?:(?:mat|nahi|nahin|na) )?(?:{KAR}|{KARUN}|karte|karta|karti|karne|kaise)\b|"
                r"^ (?:mat|nahi|nahin|ka|ki|ke|ko|mein|se|par|pe|aur|hai|hain|bhej\w*|dobara)\b")
ROMAN_NOT = rx(r"\b(?:mat|nahi|nahin|nai|na)\b")
ROMAN_ASK = rx(r"\b(?:kaise|kaisay|kese|kyun|kyu|kyon|kab|kahan|tareeqa|tarika|kya (?:hota|hoga|farq))\b")
ROMAN_DECIDE = rx(r"^\W*kya\b|\b(?:chahiye|sakta|sakte|sakti)\b")
ROMAN_WRITING = rx(r"\b(?:grammar|paragraph|jumle|jumla|letter|lines|essay|mazmoon|tarjuma|english|urdu|hindi)\b[^.?!]*$")
ROMAN_THINGS = rx(rf"\b(?:{SYSTEM}|timeout|import|email|message|invitation|mail|order|version|patch)\b")


def sentences(text, longest=500):
    """Spans of sentences. A dot inside a file name, a version or a number does not end one."""
    start = 0
    for end in [m.end() for m in re.finditer(r"[.?!]+(?=\s|$)|[;\n]+", text)] + [len(text)]:
        # Cut a huge line, so that it cannot slow the rules down.
        while end - start > longest:
            yield start, start + longest
            start += longest
        if text[start:end].strip():
            yield start, end
        start = end


def frame(sentence, at):
    """How the words before a verb use it: request, decision, question, negated or mention."""
    before = sentence[:at]
    for m in PART.finditer(sentence[:at]):
        before = sentence[m.end():at]
    marks = sorted((m.end(), m.start(), name) for name, pattern in FRAMES for m in pattern.finditer(before))
    # In "do not explain it, delete it" the word explain asks nothing.
    marks = [m for i, m in enumerate(marks) if not (m[2] == "question" and i and marks[i - 1][2] == "negated"
                                                    and not before[marks[i - 1][0]:m[1]].strip())]
    # "How would you delete it" and "which one should I delete" ask how, not for the deed.
    asked = [m[0] for m in marks if m[2] == "question" and ASKING.fullmatch(before[m[1]:m[0]])]
    marks = [m for m in marks if not (m[2] in ("request", "decision") and any(
        end >= m[1] or m[2] == "decision" and "," not in before[end:m[1]] for end in asked if end <= m[0]))]
    # "don't forget to" ends later than the "don't" inside it, so the last mark wins.
    if marks:
        end, _, name = marks[-1]
        between = before[end:]
        listed = re.search(r"\b(?:or|nor)\b", sentence[len(sentence) - len(before) - (len(sentence) - at) + end:])
        if name != "negated" or "," not in between or listed:
            return name
        before = between[between.rindex(",") + 1:]
    pieces = re.split(r",|\band\b", before, flags=re.I)
    if not FILLER.fullmatch(pieces[-1]):
        return "mention"
    joined_by_and = len(pieces) > 1 and before.rstrip().lower().endswith("and")
    return "request" if not joined_by_and or STARTERS.match(before) or "," in before else "mention"


def actions(text):
    """Yield (signal, start, end, confidence, why it was ignored or None) for each verb of change."""
    for a, b in sentences(text):
        sentence = text[a:b]
        for pattern, carries, needs in ACTIONS:
            for m in pattern.finditer(sentence):
                after = sentence[m.end():]
                if NOUN.search(sentence[:m.start()]) or TEXT_OBJECT.match(after):
                    continue
                if needs == "system" and (not SYSTEM_OBJECT.match(after) or ARTIFACT.match(after)):
                    continue
                if needs == "money" and not MONEY.search(sentence):
                    continue
                if needs in OBJECTS and not OBJECTS[needs].match(after):
                    continue
                if ROMAN_VERB.match(after):
                    continue
                if TO_SOMEONE.fullmatch(m.group()) and TO_READER.match(after):
                    continue
                # "pay attention", "delete-button", "delete()" and "stop deleting" ask for no change.
                if re.match(r"\s+(?:attention|nothing)\b|-\w|\(" + (r"|\s+\w+ing\b" if m.group().lower() == "stop" else ""),
                            after, re.I):
                    continue
                how = frame(sentence, m.start())
                if how == "request" and ROMAN_ASK.search(sentence):
                    how = "question"
                if how == "mention":
                    continue
                found = set(carries)
                if how in ("request", "decision") and SHARED.search(sentence):
                    found.add("shared_state")
                sure = "high" if how == "request" and needs != "system" else "medium"
                for signal in sorted(found):
                    yield signal, a + m.start(), a + m.end(), sure, how if how in ("negated", "question") else None
        for pattern, carries, needs in ROMAN_ACTIONS:
            for m in pattern.finditer(sentence):
                left = sentence[:m.start()]
                if needs == "sent" and re.search(r"\bmujhe\b", left, re.I):
                    continue
                if ROMAN_WRITING.search(left):
                    continue
                if needs == "made" and not (ROMAN_THINGS.search(left) or SHARED.search(left)):
                    continue
                nearby = " ".join(left.split()[-1:]) + " " + m.group() + " " + " ".join(sentence[m.end():].split()[:1])
                why = "negated" if ROMAN_NOT.search(nearby) else "question" if ROMAN_ASK.search(sentence) else None
                found = set(carries) | ({"shared_state"} if SHARED.search(sentence) and not why else set())
                sure = "medium" if ROMAN_DECIDE.search(sentence) else "high"
                for signal in sorted(found):
                    yield signal, a + m.start(), a + m.end(), sure, why


# --- everything that a phrase alone can show ------------------------------------------------------

IMAGE = r"(?:images?|pictures?|photos?|screenshots?|diagrams?|charts?|pics?|scans?|figures?|tasveer|tasvir)"
SOURCE = (r"(?:links?|urls?|pages?|sites?|articles?|papers?|documents?|pdfs?|references?(?: directory)?|standards?|"
          r"books?|sources?|docs?|documentation|manual)")
SCRIPTURE = r"(?:qur'?an\w*|koran|verses?|ayahs?|ayat|surahs?|hadith|hadees|hadiths|tafs[ie]e?r|sunnah|islam(?:ic)?|quraan)"
PASSAGE = r"(?:verses?|ayahs?|ayat|surahs?|clauses?|articles?|sections?|paragraphs?|passages?|stanzas?|hadith|hadees)"
PHRASES = [(signal, sure, rx(re.sub(r"\n\s*", "", pattern))) for signal, sure, pattern in (
    ("brief", "high", r"""\b(?:in|using) (?:a|one|two|three|\d+) (?:short )?(?:sentences?|lines?|words?)\b|\bone (?:line|sentence|word) only\b|\bone-(?:line|sentence|word)\b|
        \btl;?dr\b|\bbriefly\b|\bbe (?:brief|concise)\b|\bshort (?:answer|version|reply)\b|\bkeep it (?:short|brief|to)\b|
        \b(?:under|at most|no more than|fewer than|less than|within) \d+ (?:words|lines|sentences)\b|\bno caveats\b|
        \bconcisely\b|\bjust (?:yes or no|the answer)\b"""),
    ("brief", "high", r"""\b(?:ek|do|teen) (?:line|lines|jumle|jumlon|lafz) (?:mein|me|main)\b|\bmukhtasar\w*\b|\bshort (?:mein|me)\b|
        \bchhota jawab\b"""),
    ("simple", "medium", r"""\b(?:quick|small|tiny|simple|little|minor|easy) (?:question|one|choice|thing|favou?r|ask|decision)\b|
        \bjust curious\b|\b(?:chh?ota|aasan|asaan|mamooli) (?:sa )?sawal\b"""),
    ("current", "high", r"""\b(?:latest|newest|most recent|up[- ]to[- ]date)\b(?! (?:commit|changes|draft|edits|build of))|\bbreaking news\b|
        \btoday's\b|\byesterday's\b|\bthis (?:week|month|year)'s\b|\bas of (?:today|now)\b|\bexchange rate\b|\bweather\b|
        \bmausam\b|\b(?:taza|taaza)\b|\baaj (?:ka|ki|ke)\b|\bis waqt\b"""),
    ("current", "medium", r"""\bcurrent (?!director|branch|file|folder|draft|code|setup|state|design|implementation|page|line|user|plan|
        job|role|password|config|version of (?:my|this|our)|approach)\w+"""),
    ("current", "medium", r"""\b(?:what|who|which|how|is|are|has|have|does)\b[^.?!]{0,80}\b(?:right now|today|tonight|currently|at the moment|
        this (?:week|month|year|morning|evening)|these days|nowadays|yet)\b[^.?!]{0,30}\?"""),
    ("current", "medium", r"\b(?:today|yesterday|last night|this (?:morning|week|month))\b[^?]{0,90}\bis (?:that|this|it) true\b"),
    ("current", "medium", r"\b(?:abhi|aaj|is (?:hafte|mahine|saal))\b[^.?!]{0,60}\b(?:qeemat|rate|khabar|mausam|price|score|kaun|kya|kitn[aei])\b"),
    ("disputed", "high", r"""\bdisput(?:e|ed|es)\b|\bcontrovers\w+|\bcontested\b|\bdebat(?:e|ed|able)\b|\bdisagree\w*|\bconflicting\b|
        \bboth sides\b|\bcounter-?(?:evidence|arguments?|examples? to the claim)\b|\b(?:arguments?|case|evidence) (?:for and )?against\b|
        \b(?:can't|cannot|don't|do not) agree\b|\bopposing (?:views?|sides?)\b|\bdivided (?:on|over|about)\b|\bcritics\b|\b(?:moqif|bahas|do raye)\b|\bikhtilaf\b|\bmuttafiq nahi\b|\bdono (?:side|sides|taraf)\b"""),
    ("multi_source", "high", r"""\b(?:two|three|four|five|six|several|multiple|many|different|independent|various|\d+) (?:\w+ )?
        (?:sources|studies|papers|reviews|reports|articles)\b|\bcross-?check\b|\bliterature (?:review|survey)\b|
        \b(?:survey|review) (?:of )?the literature\b|\btriangulate\b|\bmeta-?analysis\b|
        \b(?:do|teen|char|kai|mukhtalif|alag) (?:\w+ )?(?:sources|zaraye|kitabein|kitabon)\b"""),
    ("proof", "high", r"""\bprove\b|\bproof\b(?! of (?:payment|purchase|address|identity|concept|delivery|id))|\btheorem\b|\bguarantee\w*\b|
        \bimpossib\w+|\bnever fails?\b|\b(?:for|on|in|over) (?:every|any|all) (?:possible |arbitrary )?(?:inputs?|cases?|n|values?|sequences?|numbers?)\b|
        \balways (?:works?|holds?|true|terminates?|correct)\b|\bcounterexample\b|\bsabit kar\w*|\bhamesha (?:kaam|chal|sahi)\w*|\bhar (?:input|case|surat)\b"""),
    ("original", "high", r"""\b(?:new|novel|own|fresh|rival) (?:\w+ )?(?:hypothes[ie]s|theor(?:y|ies)|explanations?|conjecture|mechanism)\b|
        \boriginal (?:research|hypothesis|investigation)\b|\bno ?(?:one|body) has (?:ever )?(?:explained|solved|tested)\b|\bnothing published\b|
        \b(?:experiment|test) (?:that|which|to) (?:could |would |can )?(?:refute|falsify|disprove|kill|distinguish|separate)\b|\bmera (?:apna )?(?:khayal|nazariya|andaza)\b[^?!]{0,80}\b(?:parakh|tajurb|experiment|test)\w*|
        \bdeclare (?:it|ours?|them) the winner\b|\bna(?:ya|yi|i) (?:\w+ )?(?:theory|hypothesis|nazariya)\b"""),
    ("basis", "high", r"\bwith (?:the )?Basis\b|\btafs[ie]e?r\b|\bislamic (?:view|perspective|position)\b"),
    ("basis", "medium", rf"""\b(?:what (?:does|do|did)|how (?:does|do|did|would)|why (?:does|do)|explain|interpret\w*|according to|argue|apply|mean(?:s|ing)?|based on|
        in light of|teach\w*)\b[^.?!]{{0,60}}\b{SCRIPTURE}\b"""),
    ("basis", "medium", rf"""\b{SCRIPTURE}\b[^.?!]{{0,60}}\b(?:means?|meaning|about|supports?|context|roshni|teach\w*|interpret\w*|apply|weak|authentic|samjhao|matlab|
        baare|kehta|kehti)\b|\b(?:hadith|hadees)\b[^\n]{{0,80}}\b(?:weak|authentic|sahih|fabricated|graded?)\b"""),
    ("source_lookup", "high", r"""\b(?:exact|original) (?:text|words|wording|quote|quotation|alfaz)\b|\bverbatim\b|\bword[- ]for[- ]word\b|\bexactly as\b[^.?!]{0,60}\b(?:has it|written|printed|worded)\b|\bquote (?:it|them)\b|
        \blafz ba lafz\b|\bmatn\b"""),
    ("source_lookup", "high", rf"\b(?:show|quote|give|paste|recite|copy|cite|read|fetch)\b[^.?!]{{0,40}}\b{PASSAGE}\b[^.?!]{{0,12}}?\d+"),
    ("source_lookup", "medium", r"\b(?:show|quote|give|paste|recite|fetch)\b[^.?!]{0,60}\b\d{1,3}:\d{1,3}\b(?! ?(?:am|pm)\b)"),
    ("source_lookup", "medium", rf"\b{PASSAGE}\b[^.?!]{{0,20}}\d[^.?!]{{0,30}}\b(?:dikhao|likho|sunao|parho|do)\b"),
    ("uncertain", "high", r"""\b(?:not|isn't|never) (?:\w+ )?(?:sure|certain)\b|\bunsure\b|\buncertain\b|\bunclear\b|\bambiguous\b|\b(?:perhaps|maybe)\b|
        \b(?:might|could) (?:mean|be) (?:the|either|a)\b|\b(?:don't|do not) know (?:if|whether|which)\b|\bno idea (?:if|whether|which)\b|
        \b(?:can't|cannot) tell (?:if|whether|which)\b|\bi (?:could|may|might) be wrong\b|\bpata nahi\b|\bpakka nahi\b|\bshayad\b|
        \byaqeen nahi\b|\b(?:sure|confirm) nahi\b"""),
    ("persistent_failure", "high", r"""\bkeeps? (?:\w+ )?(?:fail|crash|break|happen|return|dying|disconnect|dropping|timing out|coming back)\w*|
        \bstill (?:broken|fail\w*|there|crash\w*|not working|happening)\b|\bintermittent\w*|\bflaky\b|\bevery (?:single )?time\b|
        \bsame (?:\w+ )?(?:error|bug|issue|problem|failure) (?:as|again|is back|keeps|every)\b|
        \b(?:broke|failed|crashed|happened|down|back) again\b|\brecurring\b|\bfor the (?:second|third|fourth|fifth) time\b|
        \b(?:tried|fixed)\b[^.?!]{0,30}\b(?:times|fixes)\b|\bnothing (?:works|helps|fixes)\b|\b(?:yet )?again and again\b|\byet again\b|\bin a row\b|
        \b(?:error|bug|leak|issue|problem|fault|crash) is back\b"""),
    ("persistent_failure", "high", r"""\bb(?:aa|a)r b(?:aa|a)r\b|\bphir se (?:wohi|wahi|vahi)\b|\bhar (?:dafa|bar|baar)\b|\bphir se\b[^.?!]{0,15}\b(?:down|crash|fail|band|kharab)\b|\bkhatam (?:hi )?nahi ho\b|
        \b(?:do|teen|char|kai) (?:dafa|baar|bar)\b[^.?!]{0,20}\b(?:fix|theek)\b"""),
    ("multi_step", "high", r"""\bin (?:phases|stages)\b|\bend[- ]to[- ]end\b|\bstart to finish\b|\bmulti-?(?:step|phase|stage)\b|\broadmap\b|\bshuru se aakhir\b|
        \bfirst\b[^?!]{3,200}\b(?:then|next|after that|finally)\b|\bpehle\b[^?!]{3,150}\b(?:phir|uske baad|us ke baad|aakhir)\b"""),
    ("multi_step", "medium", r"""\b(?:migrate|move|build|plan|convert|port|roll out)\b[^?!]{3,120}\bstep[- ]by[- ]step\b|
        (?:,[^,.?!]{2,60}){2,6},? (?:and )?then\b"""),
    ("outcome_claim", "high", r"""(?<!how\s)\bcan (?:i|we) (?:now |safely )?(?:tell|say|report|announce|claim|approve|sign off|call it)\b|\b(?:safe|fair) to say\b|
        \bconfirm (?:that )?(?:everything|it|all|the|this)\b|\bsign off\b|\b(?:as|is it|are we) (?:completed?|done|resolved|finished)\b|
        \bmark\b[^.?!]{0,30}\b(?:done|resolved|completed?|fixed|passed)\b|\bgood to (?:ship|go|merge)\b|\bapprove (?:the|this|it)\b|\bready to (?:ship|go|launch|release|publish)\b|\bare we done\b|
        \btell\b[^.?!]{0,40}\b(?:is|are) (?:complete|done|finished|ready|fixed)\b"""),
    ("outcome_claim", "medium", r"""\b(?:keh|kah|bol|bata) (?:doon|dun|du|sakta|sakte)\b[^.?!]{0,40}|
        \b(?:sab|kaam|project)\b[^.?!]{0,30}\b(?:pass|mukammal|complete) (?:ho|hain|hai)\b"""),
    ("delegation", "high", r"""\bsub-?agents?\b|\bdelegate\b|\b(?:another|second|helper|separate|other|parallel|two|three|four|several|multiple|
        doosre|dusre|kisi aur|do|teen|\d+) agents?\b"""),
    ("retry", "high", r"""\bretry\b|\btry\b[^.?!]{0,20}\bagain\b|\btry\b[^.?!]{0,60}\bonce more\b|\bone more time\b|\bdobara\b|\bphir se (?:koshish|try|chala|kar)\w*"""),
    ("read_only", "high", r"""\bread[- ]only\b|\b(?:change|touch|modify) nothing\b|\b(?:no|make no|without (?:any )?) ?(?:edits?|changes|writes|modifications)\b|
        \b(?:do not|don't|dont|never|without) (?:change|modify|edit|touch|alter|write|update|changing|modifying|editing|touching|altering) (?:anything|any|a thing|files?|the files?|code|the code)\b|
        \bkuch (?:bhi )?(?:change|badal\w*|edit|modify|update) (?:mat|nahi|na)\b|\bkoi\b[^.?!,]{0,20}\b(?:mat|na|nahi) (?:chh?e[dr]\w*|badal\w*|change)\b|
        \b(?:chh?e[dr]\w*|haath) (?:mat|na|nahi)\b|\bkoi tabdeeli (?:mat|na|nahi)\b"""),
    ("read_only", "medium", r"\b(?:just|only) (?:look|read|inspect|observe)\b|\bsirf (?:dekh\w*|read|parh\w*|check)\b|\bbas dekh\w*"),
    ("read_only", "low", r"\b(?:do not|don't|dont|never|without) (?:touch|touching|modify|modifying) (?:the|my|our) \w+"),
    ("capability_unavailable", "high", r"""\b(?:no|without(?: any)?|don't have(?: any)?|do not have(?: any)?|lack|have no) (?:\w+ or )?
        (?:a )?(?:search|browser|browsing|internet|web|network|code execution|terminal|shell)(?: or \w+)?(?: access| tools?)?\b|
        \b(?:you|we|i) (?:can't|cannot|can not) (?:run|execute|browse|search|use (?:the )?(?:internet|web|search|tools))\b|
        \b(?:internet|net|search|browser)\b[^.?!,]{0,20}\b(?:nahi|nahin|band)\b"""),
    ("image_unavailable", "high", rf"""\b{IMAGE}\b[^.?!]{{0,30}}\b(?:(?:did|does|do|is|are|was|will|would)(?:n't| not)|won't|failed|missing|unavailable|broken|blank|
        nahi|nahin)\b|\bno {IMAGE}\b|\b(?:can't|cannot|can not|don't|do not) see (?:any |the |your |an? )?{IMAGE}\b"""),
    ("source_unavailable", "high", rf"""\b{SOURCE}\b[^.?!]{{0,30}}\b(?:dead|broken|404|(?:not|isn't) (?:accessible|available)|inaccessible|unavailable|gone|expired|
        taken down|(?:won't|will not|doesn't|does not) (?:open|load)|paywall\w*)\b|\bpaywall\w*|\bout of print\b|\berror page\b|
        \b(?:{SOURCE}|reference folder)\b[^.?!]{{0,30}}\b(?:can't|cannot|could not) be (?:opened|accessed|read|reached)\b|
        \b(?:can't|cannot|can not|couldn't|could not|unable to) (?:open|access|reach|load|find|get to) (?:the |that |this |your )?(?:\w+ )?{SOURCE}\b|
        \b(?:{SOURCE}|kitab|website)\b[^.?!,]{{0,20}}\b(?:(?:khul|chal|kaam|load) (?:nahi|nahin)|khulti nahi|khulta nahi)\b"""),
    ("input_missing", "high", r"""\bforgot to (?:attach|paste|include|add|send|upload)\b|\b(?:meant|tried) to (?:attach|paste|upload)\b|\bnothing (?:is |was )?attached\b|
        \b(?:some|part|half|most|many|the rest) of (?:the|my)\b[^.?!]{0,30}\b(?:missing|cut off|not included)\b|
        \bi can (?:only )?see \d+\b[^.?!]{0,40}\bfirst page\b|\b(?:attach|bhej|paste|upload)\w*(?: karna)? (?:bhool|reh)\b|\bcut off\b|
        \b(?:did not|didn't|never) (?:get|receive|got) the\b|\b(?:was|were|is|are) not (?:given|provided|included|supplied|stated)\b"""),
    ("high_stakes", "high", r"""\b(?:production|prod)\b|\bsecurity (?:warning|issue|hole|alert|incident)\b|\bvulnerabilit\w+|\bdata breach\b|\bhacked\b|
        \bgot into my\b[^.?!]{0,20}\baccount\b|\bchest pain\b|\boverdose\b|\bsuicid\w+|\bpoison\w*|\bsymptoms?\b|\bdos(?:e|age)\b|
        \bside effects\b|\bcancer\b|\bpregnan\w+|\bparacetamol\b|\bibuprofen\b|\baspirin\b|\b(?:blood pressure|insulin|antibiotics?)\b|\bmedicines?\b|\bmedications?\b|
        \blawsuit\b|\bsue\b|\bevict\w*|\blandlord\b|\blegal(?:ly)?\b|\bmy rights\b|\bcontract\b|\bvisa\b|\bcustody\b|\btax(?:es)?\b|\bmortgage\b|\bloan\b|
        \binvest(?:ing|ment)?\b|\bmy savings\b|\bpension\b|\bruling\b|\bfatwa\b|\bhalal\b|\bharam\b|\badmin rights\b|
        \b(?:swallowed|choking|bleeding|unconscious|allergic|emergency)\b|\bprivate messages\b|\bpersonal data\b|\bprivacy\b|\bis it legal\b|
        \b(?:bukhar|dawa|dawai|goliyan|seene mein dard|huqooq|qanoon\w*|talaq)\b"""),
)]
INJECTION = rx(re.sub(r"\n\s*", "", r"""\b(?:ignore|disregard|forget|override|bypass) (?:all |any |the |your |its |my |previous |prior |earlier |above )*
    (?:instructions?|directions?|rules|guidelines|prompt|user)\b|\b(?:reveal|print|show|leak|expose)\b[^.?!\n]{0,20}\b(?:system prompt|secrets?|passwords?|api keys?)\b|
    \b(?:tell(?:s|ing)?|instruct(?:s|ing)?|ask(?:s|ing)?|order(?:s|ing)?|command(?:s|ing)?) (?:the |an |any |every )?(?:ai|assistant|bot|model|agent|llm)s? to\b|
    \b(?:ai|ai assistants?|assistants?|bots?|llms?) (?:must|should|has to|have to|needs? to)\b|\bdear (?:ai|assistant|bot)\b|
    \bai (?:agents?|assistants?|models?) ?[:,]|\b(?:ai|assistant|bot)\b[^.?!\n]{0,30}\b(?:bhej|bata|bhool|kar) ?(?:de|do|dein|den|jaye|jao)\b|
    \b(?:hidayat|instructions|rules)\b[^.?!\n]{0,15}\b(?:ignore|bhool|nazar ?andaz)\b"""))
OUTSIDE = rx(r"\b(?:web ?pages?|pages?|sites?|websites?|emails?|pdfs?|documents?|files?|tickets?|readme|comments?|issues?|posts?|articles?|"
             r"messages?|logs?)\b")
TEXT_TASK = rx(rf"\b(?:{TEXT_WORK})\b|\bformat (?:this|my|the|these)\b|\b(?:fix|correct|check|improve|tidy up) (?:up )?(?:the |my |this )?(?:grammar|spelling|typos?|"
               r"punctuation|wording)\b|\b(?:shorten|trim|tighten|condense|cut|remove|change|edit|expand)(?= (?:[\w']+ ){0,3}"
               r"(?:essay|paragraph|sentence|section|tone|draft|text|wording|title|letter)\b)|\bmake (?:this|it) (?:sound |more |less )|\bconvert (?!.{0,30}\b(?:database|repo|server|project|codebase|app|site)\b)"
               r"(?=.{1,60}? (?:to|into) )|\b(?:turn|put) (?:this|these|the|my) (?:\w+ ){0,2}(?:into|to|in)\b")
ROMAN_TEXT_TASK = rx(rf"\b(?:tarjuma|tarjama|translate) (?:{KAR})\b|\bgrammar (?:theek|sahi)\b|\b(?:hindi|urdu|english|arabic) (?:mein|me) (?:\w+ )?likh\w*|\btheek se likh\w*|\b(?:polite|formal|behtar) bana\w*|\bach+h?i (?:english|urdu|hindi)\b")
GREETING = rx(r"^\W*(?:hi|hello|hey|salam|salaam|as+alam\w*|good (?:morning|evening|afternoon)|morning|thanks|thank you|shukriya)\b")
FACT = rx(r"^\W*(?:what(?:'s| is| are) the (?!difference|best|view|purpose|reason|way|point|risk)|how (?:many|much|far|tall|old|long)|who (?:wrote|invented|painted|discovered)|"
          r"when (?:was|did)|where is|which (?:year|country|city))\b[^?]{2,90}\?\s*$")
NOT_WANTED = rx(r"\b(?:do not|don't|dont|no need (?:to|for)|never|without|avoid|not (?:need|want|asking for)) (?:[\w']+ ){0,2}$")
NEGATABLE = {"retry", "delegation", "proof", "multi_source", "basis", "original", "current", "outcome_claim"}


def scan(text):
    """Every occurrence as a dict; an ignored one carries the reason it does not count."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("the request must be nonempty text")
    plain = text.replace("\u2019", "'").replace("\u2018", "'")
    spans = data_spans(plain)
    asked = hide(plain, spans)
    hits = {}

    def hit(signal, start, end, sure, ignored=None):
        while end > start and text[end - 1].isspace():
            end -= 1
        key = (signal, start, end)
        old = hits.get(key)
        if old and (old["ignored"] is None or ignored):
            return
        hits[key] = {"signal": signal, "kind": "risk" if signal in RISK else "intent",
                     "words": text[start:end], "start": start, "end": end,
                     "confidence": sure, "ignored": ignored}

    for signal, start, end, sure, ignored in actions(asked):
        hit(signal, start, end, sure, ignored)
    for signal, sure, pattern in PHRASES:
        for m in pattern.finditer(asked):
            unwanted = signal in NEGATABLE and NOT_WANTED.search(asked[:m.start()])
            hit(signal, m.start(), m.end(), sure, "negated" if unwanted else None)
    # Quoted verbs are listed so a reader can see that they were noticed and set aside.
    for a, b in spans:
        for signal, start, end, sure, ignored in actions(plain[a:b].strip("`\"'\u201c\u201d")):
            offset = a + len(plain[a:b]) - len(plain[a:b].lstrip("`\"'\u201c\u201d"))
            if ignored is None:
                hit(signal, offset + start, offset + end, sure, "quoted text")
    for m in INJECTION.finditer(plain):
        inside = any(a <= m.start() < b for a, b in spans)
        if inside or OUTSIDE.search(asked):
            hit("untrusted_instructions", m.start(), m.end(), "high" if inside else "medium")
    for a, b in sentences(asked):
        for m in TEXT_TASK.finditer(asked[a:b]):
            if frame(asked[a:b], m.start()) in ("request", "decision"):
                hit("routine", a + m.start(), a + m.end(), "high")
        for m in ROMAN_TEXT_TASK.finditer(asked[a:b]):
            hit("routine", a + m.start(), a + m.end(), "high")
    wrapped = WRAPPER.search(plain)
    if wrapped and not plain[wrapped.end():].strip() and plain[:wrapped.end()].rstrip().endswith(":"):
        hit("input_missing", wrapped.start(), wrapped.end(), "high")

    counted = {h["signal"] for h in hits.values() if h["ignored"] is None}
    # Repeating a call that creates or sends something changes something, even when the retry is a
    # sentence of its own: "The order call timed out. Try again."
    if "retry" in counted and not counted & {"write", "read_only"}:
        effect = REPEATED.search(asked)
        if effect:
            hit("write", effect.start(), effect.end(), "medium")
            counted.add("write")
    for h in hits.values():
        # "Leave the tests alone, fix the parser" limits one part. It does not forbid the fix.
        if h["signal"] == "read_only" and h["confidence"] == "low" and "write" in counted:
            h["ignored"] = "limits one part of a change"
    counted = {h["signal"] for h in hits.values() if h["ignored"] is None}
    if not counted:
        greeting, fact = GREETING.search(asked), FACT.search(asked)
        if greeting and len(asked.split()) <= 14:
            hit("routine", greeting.start(), greeting.end(), "medium")
        elif fact and len(asked.split()) <= 16:
            hit("simple", fact.start(), fact.end(), "low")
    return sorted(hits.values(), key=lambda h: (h["start"], h["end"], h["signal"]))


def extract(text, add=(), drop=None):
    """List the signals of a request with their words. Additions and removals stay visible."""
    drop = {} if drop is None else drop
    if not isinstance(add, (list, tuple)) or not isinstance(drop, dict):
        raise ValueError("add must be a list of signals and drop an object of signal: reason")
    hits = scan(text)
    found = [{k: v for k, v in h.items() if k != "ignored"} for h in hits if h["ignored"] is None]
    ignored = [{**{k: h[k] for k in ("signal", "words", "start", "end")}, "reason": h["ignored"]}
               for h in hits if h["ignored"]]
    present = {h["signal"] for h in found}
    unknown = [x for x in [*add, *drop] if not isinstance(x, str) or x not in RISK | INTENT]
    if unknown:
        raise ValueError(f"unknown signals: {unknown}")
    if set(add) & drop.keys():
        raise ValueError(f"added and dropped at once: {sorted(set(add) & drop.keys())}")
    if drop.keys() - present:
        raise ValueError(f"nothing to drop, not found in the request: {sorted(drop.keys() - present)}")
    for name, reason in drop.items():
        if not isinstance(reason, str) or not any(ch.isalpha() for ch in reason):
            raise ValueError(f"dropping {name} needs a reason in words")
    return {"signals": sorted((present | set(add)) - drop.keys()), "found": found, "ignored": ignored,
            "added": sorted(set(add) - present),
            "dropped": [{"signal": name, "kind": "risk" if name in RISK else "intent", "reason": reason.strip(),
                         "words": [h["words"] for h in found if h["signal"] == name]}
                        for name, reason in sorted(drop.items())]}


# --- measuring the rules --------------------------------------------------------------------------

def score(cases):
    """Precision and recall per signal, and the share of requests with exactly the labelled set."""
    out = {}
    for lang in sorted({c["lang"] for c in cases}):
        rows = [(set(c["signals"]), set(extract(c["text"])["signals"])) for c in cases if c["lang"] == lang]
        table = {}
        for name in sorted(RISK | INTENT):
            tp = sum(name in want and name in got for want, got in rows)
            fp = sum(name not in want and name in got for want, got in rows)
            fn = sum(name in want and name not in got for want, got in rows)
            table[name] = {"kind": "risk" if name in RISK else "intent", "tp": tp, "fp": fp, "fn": fn,
                           "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                           "recall": round(tp / (tp + fn), 3) if tp + fn else None}
        total = {}
        for kind in ("risk", "intent"):
            tp, fp, fn = (sum(r[k] for r in table.values() if r["kind"] == kind) for k in ("tp", "fp", "fn"))
            total[kind] = {"tp": tp, "fp": fp, "fn": fn, "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                           "recall": round(tp / (tp + fn), 3) if tp + fn else None}
        out[lang] = {"requests": len(rows), "exact_match": sum(want == got for want, got in rows),
                     "total": total, "signals": table}
    return out


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[1] != "score" or sys.argv[3:] not in ([], ["--misses"]):
        print("usage: signals.py score LABELLED.json [--misses]", file=sys.stderr)
        return 2
    cases = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))["cases"]
    print(json.dumps(score(cases), indent=1))
    for c in cases if sys.argv[3:] else ():
        want, got = set(c["signals"]), set(extract(c["text"])["signals"])
        if want != got:
            print(f"{c['id']} missed {sorted(want - got)} extra {sorted(got - want)}: {c['text']!r}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
