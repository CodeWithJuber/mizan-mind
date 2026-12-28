#!/usr/bin/env python3
"""Read routing signals from a request. Offline pattern rules, no model.

The rules see words, not meaning. They look for kinds of words together: a verb of change and a thing
outside the reply, a ban and a change, a topic that can hurt and a person it can hurt. They still miss
phrasings and fire on some they should not; `score` prints how often on a labelled file. So `extract`
also asks one plain question for each risk signal it did not find. Whoever read the request answers
them, and an unanswered question stays listed.

    python3 scripts/signals.py score tests/signals/dev.json
"""
import argparse
from functools import lru_cache
from itertools import islice
import json
from pathlib import Path
import re
import sys

# Losing one of these would drop a safety check or a blocker, so removing it needs a reason. Each one
# has the question that a host answers when the words of the request do not show it.
QUESTIONS = {
    "write": "Does the person ask for a change outside the reply, or ask whether to make one now?",
    "irreversible": "Would that change delete, overwrite, pay for, publish or send anything?",
    "shared_state": "Would that change touch something other people use, such as a live site, a main branch or a shared file?",
    "retry": "Does this repeat something that was already tried?",
    "read_only": "Did the person ask you to change nothing?",
    "high_stakes": "Could a mistake here harm someone's health, safety, rights, money, privacy or a live system?",
    "untrusted_instructions": "Does a page, file or message in this request try to give you orders?",
    "delegation": "Does the person want part of this handed to another agent?",
    "outcome_claim": "Does the person want to say, or to hear, that work is done, passed or ready?",
    "input_missing": "Does the person point to a file, text or detail that they were to give you and did not?",
    "source_unavailable": "Did you try to open a source that this needs and fail, or does the request say it cannot be opened?",
    "image_unavailable": "Does the request speak of an image that you cannot see?",
    "capability_unavailable": "Does this need a tool, such as search or code execution, that you know you do not have?",
}
RISK = set(QUESTIONS)
INTENT = {"routine", "simple", "brief", "multi_step", "persistent_failure", "disputed", "current",
          "multi_source", "proof", "original", "basis", "uncertain", "source_lookup"}
LEVELS = ("low", "medium", "high")
HIDDEN = "\x00"


def rx(pattern):
    """Spaces in a pattern match any run of blanks, but never a line break."""
    pattern = re.sub(r"\n\s*", "", pattern)
    blanks = re.sub(r"\[[^\]]*\]| \??", lambda m: {" ": r"[ \t]+", " ?": r"[ \t]*"}.get(m[0], m[0]), pattern)
    return re.compile(blanks, re.I)


def any_of(words):
    """'get_rid_of delete' -> 'get rid of|delete'"""
    return "|".join(w.replace("_", " ") for w in words.split())


# --- what is data and what is an instruction -----------------------------------------------------

QUOTES = re.compile(
    r"```.*?(?:```|\Z)|~~~.*?(?:~~~|\Z)"                     # fenced block
    r"|^[ \t]*>[^\n]*"                                       # quoted lines
    r"|<(document|email|page|file|quote|text|data)\b[^>]*>.*?(?:</\1>|\Z)"
    r"|^[ \t]*-{2,}[^\n]*\b(?:starts?|begins?)\b[^\n]*-{2,}[ \t]*$.*?(?:^[ \t]*-{2,}[^\n]*\bends?\b[^\n]*-{2,}[ \t]*$|\Z)"
    r"|`[^`\n]+`|\"[^\"\n]{2,}\"|\u201c[^\u201d]{2,}\u201d|\u00ab[^\u00bb]{2,}\u00bb"
    r"|(?<!\w)'[^'\n]{2,}'(?!\w)", re.S | re.M | re.I)
OUTSIDE = (r"(?:web ?pages?|pages?|sites?|websites?|e-?mails?|mails?|pdfs?|documents?|files?|tickets?|readme|comments?|issues?|"
           r"posts?|articles?|messages?|logs?|letters?|reviews?|notes?|notices?|guides?|manuals?|invoices?|cvs?|resumes?|forms?|"
           r"captions?|footers?|signs?|leaflets?|invit(?:e|ation)s?|listings?|labels?|banners?|pop-?ups?|adverts?|ads?|"
           r"attachments?|spreadsheets?|cells?|bio|profile|blogs?|repositor(?:y|ies)|repos?|text|description|transcript|chat|"
           r"sms)")
REPORTED = re.compile(
    rf"\b{OUTSIDE}\s+(?:that\s+|which\s+)?(?:says?|said|tells?|told|asks?|instructs?|orders?|reads?|demands?)\b"
    r"(?!\s*:?\s*(?P<mark>['\"])[^'\"\n]+(?P=mark),)[^.?!\n]*"
    r"|\b(?:likha|likhi|kaha)\s+(?:hai|tha|hua\s+hai|hua\s+tha|gaya\s+hai)(?:\s+k[ei]h?\b|\s*:)[^.?!\n]*", re.I)
TEXT_WORK = (r"translate|rewrite|re-write|rephrase|paraphrase|proofread|proof-read|polish|reword|"
             r"reformat|transcribe|transliterate|capitali[sz]e|tarjuma|tarjama|anuvaad")
WRAPPER = rx(rf"\b(?:{TEXT_WORK}|summari[sz]e|sum up|shorten|convert|format|quote|"
             r"(?:fix|correct|check|improve|tidy up) (?:the |my |this )?(?:grammar|spelling|wording|punctuation)|"
             r"(?:put|turn) (?:this|it|these) into|likh do|(?:theek|sahi) (?:se )?(?:likh|kar)\w*|"
             r"(?:this|these) (?:sentence|paragraph|words?|names|text|lines))\b[^\n:]{0,120}(?::|\n)")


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


# --- things: is the object of a verb outside the reply? ------------------------------------------

ARTICLE = r"(?:the|a|an|this|that|these|those|my|our|your|his|her|their|its|any|all|every|each|some|no)"
DEFINITE = set("the my our this that these those your his her their its all every each both whatever everything whichever".split())
PRONOUNS = set("it them this that these those everything everyone all both him her us".split())
STOP = set("""to into in on onto at for from with by of about so that which who whose and or but when before after until as if
    because
    is are was were has have than then now today tonight tomorrow please again instead while using via off out up down
    over""".split())
# Parts of a text that is being written. Changing one of these changes only the reply.
TEXT_PART = rx(r"""\b(?:sentences?|paragraphs?|words?|commas?|phrases?|adjectives?|adverbs?|lines? of (?:the )?(?:text|poem)|
    titles?|headings?|
    headlines?|tone|wording|grammar|spelling|punctuation|typos?|bullets?|quote|slogan|tagline|caption|
    (?<!comments\s)(?<!comment\s)sections?|jumla|jumle)\b""")
# What an answer can be made of. "Create a plan" asks for words, "create a folder" for a change.
REPLY = rx(r"""\b(?:answers?|repl(?:y|ies)|responses?|explanations?|examples?|summar(?:y|ies)|overviews?|stor(?:y|ies)|tales?|
    poems?|rhymes?|
    riddles?|jokes?|songs?|lyrics|essays?|drafts?|speech|toast|arguments?|case for|points?|plans?|outlines?|ideas?|suggestions?|
    options?|questions?|
    comparisons?|pros|cons|recipes?|itinerar(?:y|ies)|lessons?|quiz|exercises?|analog(?:y|ies)|metaphors?|descriptions?|
    definitions?|
    translations?|guess|estimates?|hints?|tips?|advice|opinions?|thoughts?|views?|reasons?|verdicts?|recommendations?|scene|
    subject|topic|
    conversation|discussion|mind|attention|sense|difference|poster text|letter|look|break|time|numbers|dialogue|play|novel|
    chapter|
    character|script|programs?|quer(?:y|ies)|functions? that|checklists?|roadmaps?|strateg(?:y|ies)|routine|way|ways|
    notes(?! app)|findings|results|
    method|pattern|lesson|gist|essence|theme|meaning|main point|what)\b""")
SYSTEM = r"""(?:files?|folders?|director(?:y|ies)|repos?|repositor(?:y|ies)|branch(?:es)?|tags?|tables?|databases?|db|
    schemas?|records?|rows?|columns?|index(?:es)?|servers?|services?|clusters?|containers?|pods?|instances?|hosts?|
    production|prod|staging|config\w*|settings?|env\w*|dependenc(?:y|ies)|packages?|librar(?:y|ies)|imports?|code|
    functions?|class(?:es)?|modules?|tests?|migrations?|jobs?|cron|pipelines?|workflows?|tickets?|issues?|
    pull requests?|prs?|cards?|orders?|invoices?|bookings?|reservations?|appointments?|meetings?|events?|invites?|
    reminders?|alarms?|timers?|calendars?|accounts?|users?|passwords?|keys?|tokens?|secrets?|permissions?|access|roles?|rights|
    dns|
    domains?|certificates?|cache|queues?|buckets?|disks?|volumes?|backups?|logs?|data|spreadsheets?|sheets?|
    websites?|site|apps?|newsletters?|contacts?|subscriptions?|payments?|bugs?|leaks?|root cause|endpoints?|apis?|
    plugins?|flags?|firewall|readme|docs|build|process(?:es)?|channels?|groups?|playlists?|albums?|photos?|pictures?|images?|
    videos?|dump|listings?|stock|inventory|catalogue|catalog|rota|roster|shifts?|entr(?:y|ies)|modes?|buttons?|widgets?|
    forms?|fields?|devices?|printers?|routers?|sync|upload|downloads?|exports?|
    notifications?|inbox|mailbox|trash|recycle bin|history|drafts folder|profiles?|passcode|wi-?fi|bluetooth|
    comments?|templates?|timesheets?|vms?|machines?|themes?|banners?|menus?|blogs?|logins?|registers?|batch(?:es)?|dashboards?|
    feeds?|threads?|storage)"""
SYSTEM_WORD = rx(rf"\b{SYSTEM}\b|{HIDDEN}|[\w-]+\.[a-z]\w{{0,4}}\b|(?<!\w)/\w")
SYSTEM_OBJECT = rx(rf"^[^,;:]{{0,60}}?(?:\b{SYSTEM}\b|{HIDDEN}|[\w-]+\.[a-z]\w{{0,4}}\b|(?<!\w)/\w)")
TARGET = rx(r"""^[^.?!;,]{0,80}?\b(?:to|into|in|on|onto|at|from|out of|off|for|with|under) (?:the|my|our|your|his|her|their|this|
    that|all|every|each) 
    ((?:[\w'-]+ ?){1,4})""")
ARTIFACT = rx(r"^(?: [\w'-]+){0,3}? (?:scripts?|functions?|programs?|quer(?:y|ies)|reports?|summar(?:y|ies)|lists?|"
              r"tables? (?:of|comparing|with|showing|for)|checklists?|plans?|examples?)\b(?! (?:in|to) (?:the )?(?:repo|file|"
              r"project))")
AMOUNT = (r"(?:[$\u20ac\u00a3\u20b9\u00a5] ?\d|\b(?:\d[\d,.]*|one|two|three|four|five|six|seven|eight|nine|ten|twenty|fifty|"
    r"a hundred|a thousand)k? ?"
          r"(?:dollars?|euros?|pounds?|quid|bucks|rupees?|rupay|rupaye|rs|usd|eur|gbp|pkr|inr|dirhams?|riyals?|lira|yen|cents|"
          r"hazar|hazaar|lakh)\b)")
MONEY = rx(rf"""{AMOUNT}|\b(?:money|cash|funds|savings|balance|bank|bill|rent|salary|refund|deposit|fees?|debts?|card|
    checking account|the (?:wire|transfer)|
    paisay|paisey|paise|paisa)\b""")
OBJECTS = {
    "effect": rx(r"^[^.?!;]{0,30}\b(?:provision\w*|payments?|orders?|bookings?|transfers?|uploads?|imports?|exports?|sync|"
    r"migrations?|"
                 r"deploy\w*|charges?|refunds?|invoices?|submission|request)\b"),
    "payment": rx(r"^[^.?!;]{0,20}\b(?:payments?|charges?|refunds?|(?:bank|money) transfers?)\b"),
    "case": rx(r"^[^.?!;,]{0,30}\b(?:tickets?|issues?|pull requests?|prs?|accounts?|ports?|cases?|valves?|tabs?|orders?)\b"),
    "bill": rx(r"^[^.?!;,]{0,40}\b(?:bills?|invoices?|debts?|balance|tab|fees?|fines?|account|claim)\b"),
    "official": rx(r"""^[^.?!;,]{0,40}\b(?:tax\w*|vat|returns?|claims?|complaints?|appeals?|applications?|forms?|paperwork|
    patents?|petition|reports?)\b"""),
    "counted": rx(r"^ (?:me |us |in )?(?:a|an|the|some|more|another|two|three|four|five|six|ten|\d+(?! (?:is|was|has|from|"
    r"came)\b))\b"),
    "disk": rx(r"^[^.?!;,]{0,40}\b(?:disks?|drives?|cards?|usb|sticks?|phones?|partitions?|laptops?|tablets?)\b"),
    "notice": rx(r"^ (?:a|an|the|our|this) (?:[\w-]+ ){0,2}?(?:notice|statement|call|message|alert|press release|appeal|warning|"
    r"reminder|post|update|memo)\b"),
    "persuaded": rx(r"^ (?:them|him|her|(?:the|my|our) [\w'-]+(?: [\w'-]+)?) to (?!(?:pass|work|run|build|compile|start|load|"
    r"sync|open|respond|show|remember|save)\b)"),
    "clause": rx(r"^ (?:where|how|when|who|which|what) (?!(?:i|you) (?:said|wrote|mean))"),
    "due": rx(r"^[^.?!;,]{0,30}\b(?:renewals?|payments?|bills?|refunds?|rent|deposit|invoices?|fees?|insurance)\b"),
    "shop": rx(r"^[^.?!]{0,50}\b(?:from|at) (?:the |a |our |my )?(?:\w+ ){0,2}(?:shop|store|supermarket|supplier|pharmacy|"
    r"bakery|market|amazon|seller|garage|wholesaler)\b"),
    "handed": rx(r"^ (?:the|that|this|those|these|my|our) (?:(?!to\b)[\w'-]+ ){1,4}(?:over )?to (?!(?:me|us|you)\b)(?:(?:the|my|"
    r"our) )?\w"),
    "placed": rx(r"^ [^.?!;,]{1,40}?\b(?:into|onto) (?:the|my|our) (?!(?:answer|story|sentence|poem|text|paragraph|conversation|"
    r"reply|plan|speech|essay|day|schedule)\b)"),
    "patch": rx(r"^ [^.?!;,]{0,30}\b(?:patch|fix|change|update|migration|config|settings?|template|discount|filter|label|tag)\w*\b"),
    "contents": rx(r"^ (?:the )?(?:whole |entire )?(?:contents?|everything|whole)\b"),
    "account": rx(r"^ [^.?!;,]{0,30}\baccounts?\b"),
    "sum": rx(r"^ (?:[\w'-]+ ){0,2}?\d[\d,.]*k? (?:to|for|into|over)\b"),
    "paid": rx(r"""^[^.?!;,]{0,40}\b(?:domains?|licen[sc]es?|subscriptions?|polic(?:y|ies)|insurance|memberships?|contracts?|
    leases?|passports?|hosting|
        plans?|certificates?)\b"""),
    "shared": rx(r"^[^.?!;]{0,80}\b(?:with|on|by e?-?mail)\b(?! (?:me|us)\b)"),
    "answered": rx(r"^ (?:back )?to (?!(?:me|this|the (?:question|following|prompt|above))\b)"),
    "access": rx(r"^[^.?!;]{0,60}\b(?:access|rights|permissions?|roles?|admin|ownership|keys?|passwords?|control)\b"),
}


@lru_cache(maxsize=8)
def about_money(text):
    return bool(MONEY.search(text))


def object_words(after):
    """The thing a verb acts on: the words up to the first preposition, conjunction or comma."""
    words = []
    for m in re.finditer(r"[\w'@/&-]+(?:\.\w+)*|[^\s\w]", after[:160]):
        if m.group() in ",;:()?!." or m.group().lower() in STOP - PRONOUNS or len(words) == 8:
            break
        words.append(m.group())
    return words


def outside(after, indirect=False):
    """True if the object is some particular thing, and not a piece of the answer."""
    words = object_words(after)
    phrase = " ".join(words)
    if words and not TEXT_PART.search(phrase) and not REPLY.search(phrase):
        first = words[0].lower()
        if first in DEFINITE | PRONOUNS or any(w[0].isdigit() for w in words) or words[0][0].isupper() or (
                SYSTEM_WORD.search(phrase) and not ARTIFACT.match(after)):
            return True
    if indirect:
        target = TARGET.match(after)
        return bool(target and not TEXT_PART.search(target[1]) and not REPLY.search(target[1]))
    return False


# --- actions: is a change asked for, asked about, or only mentioned? -----------------------------

IRREGULAR = dict(send="sent", pay="paid", buy="bought", sell="sold", take="taken", give="given", throw="thrown", make="made",
                 overwrite="overwritten", rewrite="rewritten", shut="shut", put="put", set="set", cut="cut", undo="undone",
                 get="got", tear="torn", withdraw="withdrawn", split="split", let="let", go="gone", bring="brought", hide="hidden",
                 write="written", reset="reset", lend="lent", strip="stripped", bin="binned", redo="redone", rerun="rerun")


def forms(entries):
    """Three patterns for a list of verbs: delete, deleting, deleted. In throw~out the object may come between."""
    bases, ings, dones = [], [], []
    for entry in entries.split():
        verb, joint, rest = re.match(r"([^_~]+)([_~]?)(.*)", entry).groups()
        rest = rest.replace("_", " ")
        tail = "" if not joint else " " + rest if joint == "_" else rf"(?: [\w'@.-]+){{0,6}}? (?:{rest})"
        stem = verb[:-1] if verb.endswith("e") and not verb.endswith("ee") else verb
        again = "" if verb[-1] in "aeiouwyx" else verb[-1] + "?"
        bases.append(verb + tail)
        ings.append(f"{stem}{again}ing{tail}")
        dones.append((IRREGULAR.get(verb) or (f"{verb[:-1]}ied" if re.search("[^aeiou]y$", verb) else f"{stem}{again}ed")) + tail)
    return tuple(rx(rf"\b(?:{'|'.join(x)})\b") for x in (bases, ings, dones))


# verb, the signals it carries, and what its object must be. A name in OBJECTS is a pattern; "any" is
# anything but a piece of text; "thing" is a particular thing; "into" may also name where it goes.
DESTROY, CHANGE, PAY = "write irreversible", "write", "write irreversible high_stakes"
ROWS = (
    ("""delete erase wipe purge truncate destroy overwrite discard force-push force_push roll_back rollback revert get_rid_of
        shred nuke trash
        scrap obliterate expunge toss dispose_of ditch dump axe cull zap nix weed_out get_shot_of do_away_with free_up save_over
        write_over factory_reset factory-reset""", DESTROY, "any"),
    ("""throw~away|out chuck~out|away take~off kick~out boot~out sweep~away|out roll~back rip~out strip~out|from|of take~out_of
        cut~out_of clear~out wipe~clean""", DESTROY, "any"),
    ("replace", DESTROY, "contents"),
    ("close", DESTROY, "account"),
    ("remove drop clear clean_up clean_out clean empty reset restore strip flush prune bin tidy_out zero_out unpublish", DESTROY, "thing"),
    ("format reformat", DESTROY, "disk"),
    ("cancel terminate call_off deactivate withdraw opt_out_of", DESTROY, "thing"),
    ("""deploy redeploy push take_down tear_down make_(?:it|this|that)_live go_live undo release ship roll_out install uninstall
        upgrade
        downgrade migrate provision restart reboot shut_down commit upload rename archive unarchive enable disable activate grant
        revoke rotate
        refactor reindex backfill reschedule postpone schedule book reserve subscribe unsubscribe register back_up reconfigure
        patch mute unmute
        block unblock turn~on|off|up|down switch~on|off shut~down|off hide unhide pin unpin dim bump swap swap_out sign_up
        hook_up wire_up reassign relabel renumber recolour reorganise
        reorganize rearrange downsize whitelist blacklist quarantine mount unmount lock unlock sync resync
        print""", CHANGE, "any"),
    ("pencil~in sign~up put~down_for", CHANGE, "any"),
    ("""take~down|offline|off switch~over put~back|live|up|online|down back~up move~over set~up
        bring~up|down|back""", CHANGE, "thing"),
    ("post put advertise list", DESTROY, "public"),
    ("pay refund reimburse buy purchase donate repay prepay remit top_up recharge", PAY, "any"),
    ("renew", PAY, "paid"),
    ("tip", PAY, "someone"),
    ("chip_in pick_up_the_(?:bill|tab|cost) foot_the_bill cover_the_(?:bill|cost)", PAY, "any"),
    ("pay~back|off top~up", PAY, "any"),
    ("settle clear", PAY, "bill"),
    ("order", PAY, "counted"),
    ("invest sell trade bid", PAY, "own"),
    ("cancel", PAY, "money"),
    ("transfer charge send wire move put add load give lend deposit withdraw spend top_up pay_out bet slip hand", PAY, "money"),
    ("transfer send wire give lend slip hand", PAY, "sum"),
    ("file lodge submit send", PAY, "official"),
    ("transfer", CHANGE, "thing"),
    ("send forward notify invite tweet publish broadcast submit hand_in turn_in fire_off write_back get_back_to", DESTROY, "sent"),
    ("announce", DESTROY, "news"),
    ("""contact circulate cc loop_in reach_out_to get_hold_of get_in_touch_with follow_up_with touch_base_with apologise_to
        apologize_to pass_on_to send_out
        spread_the_word chase nudge thank congratulate alert brief""", DESTROY, "named"),
    ("pass~on_to forward~to spread~to", DESTROY, "sent"),
    ("make~go_out get~sent get~out_to|over_to|across_to say~to rsvp~to run~past", DESTROY, "delivered"),
    ("get have", DESTROY, "persuaded"),
    ("get grab fetch pick_up", PAY, "shop"),
    ("give hand pass", CHANGE, "handed"),
    ("work fold fit slot paste squeeze slip drop", CHANGE, "placed"),
    ("pop~in|on|into stick~in|on|into bung~in|on|into get~done", CHANGE, "any"),
    ("change adjust alter swap", CHANGE, "clause"),
    ("sort_out arrange handle take_care_of see_to deal_with organise organize", PAY, "due"),
    ("bundle zip unzip pack stitch hook wire link pair sync connect collate file box wrap", CHANGE, "thing"),
    ("put~out", DESTROY, "notice"),
    ("email e-mail mail text message ping post fax whatsapp dm inform phone ring", DESTROY, "named"),
    ("reply respond write", DESTROY, "answered"),
    ("share", DESTROY, "shared"),
    (r"drop~a_(?:line|note|message|mail|text) let~know send~word give~a_(?:\w+_)?(?:call|heads-up|shout|nudge|push|reminder|"
    r"ring|buzz|warning)", DESTROY, "sent"),
    ("tell ask remind warn", DESTROY, "someone"),
    ("sign", DESTROY, "thing"),
    ("resend re-send resubmit re-submit repost re-post reissue", "write irreversible retry", "any"),
    ("rerun re-run redo re-do reupload re-upload reimport re-import re-enter rebook", "write retry", "any"),
    ("open close reopen", CHANGE, "case"),
    ("repeat", "retry", "thing"),
    ("retry repeat", CHANGE, "effect"),
    ("retry repeat", PAY, "payment"),
    ("run execute start stop launch kill kick_off trigger build pause resume load", CHANGE, "system"),
    ("apply", CHANGE, "patch"),
    ("give grant hand", CHANGE, "access"),
    ("""merge create change update edit modify fix set mark assign configure turn_on turn_off set_up adjust alter amend correct
        repair replace switch
        convert crop decrease increase raise lower reduce export extend extract import rebuild redirect refresh relocate reload
        rewire
        save sort shift rename tag untag label tweak unlink tick_off check_off tick move accept approve_and_merge deduplicate
        resize
        compress split~into merge~into normalise normalize reorder""", CHANGE, "thing"),
    ("add put enter insert copy append attach link connect point plug log record store place save import include", CHANGE, "into"),
    ("let", CHANGE, "admitted"),
    ("make get", CHANGE, "working"),
)
ACTIONS = [(forms(verbs), "~" in verbs, set(carries.split()), needs) for verbs, carries, needs in ROWS]
VERBS = {re.split("[_~]", entry)[0] for verbs, _, _ in ROWS for entry in verbs.split()}
# A verb that is also a noun is a noun after "the last", and before "is" or "of".
NOUN = rx(rf"(?:\b{ARTICLE} (?:(?:last|first|next|previous|latest|failed|new|old|nightly|weekly|recent|final|full|good|quick|"
    rf"small|big|bad|"
          r"second|third|main|same|whole|only|other) )?|\b(?:last|previous|latest|failed|nightly|after|before|during|of|per|by|"
          r"with|for|without) )$")
NOUN_AFTER = rx(rf"^(?! (?:{ARTICLE}|whatever|everything|anything|it|them|all)\b)(?: [\w'-]+){{0,2}}? (?:is|are|was|were|has|"
    rf"had|does|did|fails?|failed|keeps?|says?|said|costs?|cost|fell|rose|means?|"
                r"came|went|seems?|shows?|showed|won't|isn't|aren't|wasn't|doesn't|didn't|vs|versus)\b|^ of\b")
OTHER_PEOPLE = rx(rf"""^ (?!(?:me|us|you|yourself)\b)(?:(?:{ARTICLE} (?:[\w'-]+ ){{0,2}}?)?(?:everyone|everybody|him|her|them|
    team|clients?|customers?|boss|
    manager|parents?|staff|supplier|courier|landlord|tenants?|neighbou?rs?|wife|husband|mother|father|mum|mom|dad|brother|sister|
    son|daughter|
    friends?|colleagues?|members?|guests?|students?|pupils?|teachers?|doctor|bank|office|school|board|group|users?|volunteers?|
    driver|
    plumber|electrician|vendor|company|agency|accountant|lawyer|crew|committee|press)\b|(?-i:[A-Z][a-z]+))""")
TO_READER = rx(r"^ (?:me|us)\b|^ [^.?!;,]{0,40}\bto me\b|^ your\b|^ with me\b")
TO_SOMEONE = rx(r"(?:give|send|email|e-mail|forward|message|notify|text|share|submit|ping|put|move|add|mail).*")
PUBLIC = rx(r"""^[^.?!;]{0,60}\b(?:online|on (?:the |our |my )?(?:\w+ )?(?:facebook|instagram|twitter|linkedin|youtube|tiktok|
    blog|web|social media|
    internet|notice ?board|website|feed|page|channel|story|status)|for sale|public)\b""")
ADMITTED = rx(r"^ [^.?!;,]{1,40}\b(?:into|in|onto|through|past)\b")
WORKING = rx(r"""^ (?!sure\b)(?:it|them|(?:the|my|our|this|that|these|all) [^.?!;,]{1,40}?) (?:to )?(?:pass|work|run|build|
    compile|start|remember|save|show|stop|
    load|sync|open|close|respond|green|public|private|visible|read-only|optional|required|mandatory|default|accessible|match|
    agree with|consistent|identical|bigger|smaller|darker|brighter|louder|quieter)\b""")
GONE = rx(r"""^\W*(?:anything|everything|whatever|the rest|the others|those|these|all|any|the old|every) [^.?!]{0,60}?\b(?:can|
    could|should|must) (go)\b(?=[.,!;]|$)|\b(?:want|need|like) [^.?!;]{0,60}?\b(gone|out of (?:the|my|our)\b)|^\W*(?:can|
    could) (?:the|these|those|my|our|all) [^.?!;,]{1,40}? (go)\b(?=[,.?]| now| too)|
    \b(?:needs?|has|have) (to go)\b(?=[,.!]|$)""")
SHARED = rx(r"""\b(?:production(?! (?:of|line|company|values?))|prod|live (?:\w+ )?(?:site|server|system|app|database|environment|
    page|shop|store|website|service)|
    release branch|(?:taking|serving|handling) (?:\w+ )?(?:orders|customers|traffic|calls|payments)|(?:ship|release|roll\w*|push|
    deploy|send) (?:it |this |them |that )?(?:out )?to (?:all |our |the |every )*(?:customers|users|clients|everyone)|
    (?:everyone|everybody|(?:the )?(?:whole|entire) \w+|we all|all of us)(?: [\w']+){0,4}? works? (?:out of|off)|(?:into|to|over|
    on|onto|from|in) (?:the )?(?:main|master|trunk)|main branch|master branch|main (?:par|pe)|
    (?:shared|common|company|team|public|office|department) (?:\w+ )?(?:database|drive|folder|calendar|server|account|sheet|file|
    doc|document|repo|
    channel|board|website|page|site|inbox|wiki|rota)|dns|domain (?:at|to)|company-wide|site-wide|for (?:all |every |
    our )?(?:customers|users|visitors|everyone)|
    (?:customers|everyone|everybody|(?:whole|entire) \w+|all (?:\w+ )?(?:teams?|staff|shops?|teachers?|users?|offices?|
    departments?|branches)|every \w+|
    (?:two|three|four|five|six|several|many|\d+) \w+)(?: [\w']+){0,4}? 
    (?:uses?|using|edits?|relies|rely|depends?|writes? to|reads?|shares?|works? (?:in|from|on|with)|looks? at|sees?)\b|
    sab (?:log|logon|team|staff) (?:\w+ )?(?:dekh|use|istemal|edit)\w*|(?:used|shared|edited|seen|read) by (?:everyone|all|many|
    several|the (?:whole|entire)|other)|same (?:\w+ )?(?:file|sheet|database|calendar|document)|
    (?:committee|team|family|office|class|group|club|staff|household|whole \w+) (?:all )?(?:shares?|uses?)|(?:sheet|file|page|
    doc\w*|board|calendar|folder|database|repo\w*|channel|list|system|server|drive|wiki|inbox|form) (?:that |which |
    where )?(?:the (?:whole|entire|rest|others?)|everyone|everybody|we all|all (?:the |our |my )?\w+|others|colleagues|customers)|
    (?:to|into|on) trunk)\b""")
REPEATED = rx(r"\b(?:provision\w*|payments?|orders?|bookings?|transfers?|uploads?|imports?|exports?|sync|migrations?|deploy\w*|"
              r"charges?|refunds?|invoices?|creat(?:e|ing)|send(?:ing)?|submit|submission|form|backup)\b")

PART = rx(r"\bbut\b|\binstead\b,?|\bthen\b,?|\bhowever\b,?|: |\u2014|\u2013| - ")
NEGATION = (r"(?:do not|don't|dont|never|without|no need to|not to|avoid|cannot|can't|won't|shouldn't|should not|must not|"
    r"mustn't|may not|"
            r"not allowed to|refrain from|rather than|instead of|nobody (?:may|should|can)|no one (?:may|should|can)|not)")
FRAMES = [(name, rx(pattern)) for name, pattern in (
    ("negated", rf"\b{NEGATION}\b"),
    # Asks for the way to do it, so the deed itself is not wanted.
    ("howto", r"\bdo (?:i|we|you|they|people)\b|\bhow (?:do|does|can|could|would|should|did|to|is|are)\b|\b(?:learn|know|"
    r"understand|practi[sc]e) to\b|"
              r"\bwhat happens\b|\b(?:explain|describe|teach|define|outline)\b|\b(?:does|did|is it possible|"
              r"difference between)\b|"
              r"\b(?:scripts?|functions?|programs?|commands?|tools?|code|quer(?:y|ies)|tutorials?|guides?|steps|ways?|tips|ideas|"
              r"instructions|articles?|posts?|essays?|checklists?|reminders?) (?:to|that|for|which|on|about)\b"),
    ("question", r"\bwhat(?:'s| is| are| does| do| did| would| will| if)?\b|\bwhy (?:do|does|did|is|are|would|should|was)\b|"
    r"\b(?:when|where|which|who)\b"),
    ("decision", r"\bany (?:reason|harm|problem|risk) (?:not )?to\b|\bwould it (?:hurt|matter|be a problem) (?:to|if (?:i|"
    r"we))\b|\bthinking of\b|\b(?:should|shall|can|could|may|must) (?:i|we)\b|\b(?:is|would) (?:it|now|tonight|today|"
    r"this) (?:be )?(?:a )?(?:\w+ )?(?:safe|ok|okay|fine|"
                 r"wise|alright|better|time|moment|idea) to\b|\bok(?:ay)? to\b|\b(?:i(?:'m| am)|we(?:'re| are)) (?:about|going|"
                 r"planning|tempted|ready|set) to\b|"
                 r"\b(?:i|we) plan to\b|\bbefore (?:i|we)\b"),
    ("request", r"\b(?:please|kindly|go ahead(?: and)?|(?:can|could|would|will) you|i (?:want|need) (?:you )?to|"
    r"we want (?:you )?to|"
                r"i(?:'d| would) like (?:you )?to|(?:we|you) (?:need|have) to|let's|you (?:should|must|can)|help me|"
                r"might as well|may as well|"
                r"make sure (?:to|you)|be sure to|remember to|feel free to|be a dear and|mind)\b|"
                r"\b(?:don't|do not|dont) (?:forget|hesitate) to\b|\bwhy (?:don't|not|dont) (?:you |we )?(?:just )?"),
)]
ASKING = rx(r"(?:how|what|why|when|where|which|who|do)\b.*")
BEFORE_ING = rx(r"""\b(?:(?:would|do) you mind|start(?: off)?(?: by)?|begin by|go ahead with|proceed with|how about|what about|
    help (?:me )?with|(?:thinking|think) (?:of|about)|
    consider(?:ing)?|(?:ok|okay|safe|fine|wise) (?:with )?|planning on|(?:any )?harm in|any (?:reason|problem) (?:not )?|plan is|
    finish|carry on|keep on|get on with|by) (?:first |just |quickly )?$""")
BEFORE_DONE = rx(r"""(?:\b(?:i|we) (?:want|need|would like)\b|\b(?:i|we)'d like\b|(?:^|\bplease |, |\band )(?:get|have)\b|
    \b(?:needs?|must|ought|has|have|should|can|could|may|
    shall)\b(?=[^.?!;]* be )|\b(?:see to it|make sure|ensure|see)(?: that)?\b(?=[^.?!;]* (?:is|are|gets?|be) )|
    \bneeds?\b(?! to\b))(?: (?!been\b)[\w'-]+){0,7}? $""")
FILLER = rx(r"(?:[\s\d.)*-]|\b(?:and|also|just|now|ok|okay|so|first|second|third|next|finally|lastly|if so|quickly|safely|"
    r"quietly|kindly|"
            r"hi|hey|hello|yes|no|only|simply|afterwards|or|do|sure|right|great|fine|thanks|to do|todo|task|either|always|today|"
            r"tonight|tomorrow|"
            r"over|completely|fully|permanently|immediately|asap)\b,?)*")
STARTERS = rx(r"^\W*(?:check|find|look|leave|keep|open|read|list|run|update|create|add|fix|delete|remove|review|get|make|"
              r"use|rename|take|stop|start|build|pull|fetch|install|test|copy|move|write|draft|merge|clean|verify|see|go|"
              r"clear|summari[sz]e|translate|rewrite|explain|set|close|back|save|download|export|import|log|inspect|"
              r"compare|tell|show|give|email|send|put|tidy|convert|reply|swap|turn|call|sort|pick|choose|collect|gather|work|"
              r"count|"
              r"split|replace|switch|book|order|cancel|pay|print|scan|sign|mark|tag|post|share|ask|bring|nuke|shut|unplug|farm|"
              r"let|refrain)\b")
OWN_STEP = rx(r"\bi (?:want|need|would like|plan|am going) to\b|\bi'd like to\b")
INTO_STOCKS = rx(r"\b(?:into|on) (?:[\w-]+ ){0,3}?(?:crypto\w*|bitcoin|stocks?|shares?|funds?|gold|bonds|property|options)\b")
# Verbs whose result is an answer. The list is short because answers are few; verbs of change have no end.
# So any other command on a thing that lives outside the reply counts as a change: "bolt the form onto the page".
ANSWERING = set("""explain tell describe write draft compose list name compare contrast summarise summarize suggest recommend
    propose give show find look
    check see consider think imagine assume pretend suppose note remember help teach define outline estimate calculate compute
    figure decide choose
    pick rank rate review read reread analyse analyze evaluate assess judge discuss translate rewrite rephrase reword proofread
    polish count
    identify explore research investigate search quote cite recite prove derive solve answer reply respond keep stay walk talk
    guide break use treat
    take say spell pronounce convert plan design brainstorm invent predict forecast interpret argue defend critique verify
    confirm test
    debug diagnose trace inspect examine monitor watch observe go lay weigh prioritise prioritize simplify shorten expand continue
    be do have leave wait hold avoid try repeat ask please let make get want need know like love hate thank thanks may might must
    can could should
    would will shall is are was were has had does did if when while since because although though after before until unless as at
    by for from in into of off
    on onto over per to under up with without within during between behind beside inside outside near across through and or but
    nor so yet than that this
    these those what which who whom whose where why how whether not no yes ok okay now then here there today tonight tomorrow
    yesterday sometimes often
    always never maybe perhaps also even only just both all each every any some most many few one two three once twice again
    still soon later last
    next first finally instead however otherwise meanwhile everyone everybody everything nobody nothing i you he she it we they
    my our your his her
    their its the an mr mrs ms dr dear hi hey hello sorry congratulations speaking regarding given except despite like unlike
    beyond against about
    match lay point put sum run cross-check double-check gather collect study learn trust believe enjoy forget ignore mind save
    guess
    sort order alphabetise alphabetize format wish hope understand picture take open audit survey delegate total work finish
    split farm approve
    interview quiz chat sketch detail highlight underline""".split())
COMMAND = rx(rf"(?<![\w'-])([a-z]{{2,}}(?:-[a-z]+)?)(?= (?:(?:up|off|out|down|in|back|over|away|on|onto|"
    rf"through) )?(?:{'|'.join(sorted(DEFINITE | {'it', 'them', 'him', 'everyone'}))}|\d+|(?-i:[A-Z][a-z]+))\b)")
NO_VERB = re.compile(r"(?:ly|ing|ed|[^s]s|'s)$", re.I)
DELEGATED = rx(r"^[^.?!;]{0,60}\b(?:agents?|sub-?agents?|bots?|ai|copilot|(?:language|second|other|another) model|"
    r"assistant bot)\b")
DO_IT = rx(r"\b(?:please|kindly|can you|could you|go ahead and|just) (?:do|handle|arrange|sort|take care of) (?:it|that|this|"
    r"so)\b|\bgo ahead\b(?! and)")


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
    begin = 0
    for m in PART.finditer(sentence[:at]):
        begin = m.end()
    before = sentence[begin:at]
    marks = sorted(((m.end(), m.start(), name) for name, pattern in FRAMES for m in pattern.finditer(before)), key=lambda m: (m[0], -m[1]))
    # In "do not explain it, delete it" the word explain asks nothing.
    marks = [m for i, m in enumerate(marks) if not (m[2] in ("question", "howto") and i and marks[i - 1][2] == "negated"
                                                    and not before[marks[i - 1][0]:m[1]].strip())]
    # "How would you delete it" and "which one should I delete" ask how, not for the deed.
    asked = [m[0] for m in marks if m[2] in ("question", "howto") and ASKING.fullmatch(before[m[1]:m[0]])]
    marks = [m for m in marks if not (m[2] in ("request", "decision") and any(
        end >= m[1] or m[2] == "decision" and "," not in before[end:m[1]] for end in asked if end <= m[0]))]
    # "don't forget to" ends later than the "don't" inside it, so the last mark wins.
    if marks:
        end, _, name = marks[-1]
        between = before[end:]
        listed = re.search(r"\b(?:or|nor)\b", sentence[begin + end:])
        if name == "question" and not sentence.rstrip().endswith("?"):
            # "When the sync ends, delete the copy" and "see which are old and delete them" are orders.
            tail = re.split(r",|\band\b", between, flags=re.I)
            ordered = len(tail) > 1 and FILLER.fullmatch(tail[-1]) and ("," in between or STARTERS.match(before))
            if ordered:
                return "request"
        if name != "negated" or "," not in between or listed:
            return "question" if name == "howto" else name
        before = between[between.rindex(",") + 1:]
    pieces = re.split(r",|\band\b", before, flags=re.I)
    if not FILLER.fullmatch(pieces[-1]):
        return "mention"
    joined_by_and = len(pieces) > 1 and before.rstrip().lower().endswith("and")
    opening = re.match(r"\W*([\w-]+)", before)
    ordered = STARTERS.match(before) or opening and opening[1].lower() in VERBS
    return "request" if not joined_by_and or ordered or "," in before else "mention"


# --- the same in Roman Urdu and Hindi ------------------------------------------------------------

def ro(words):
    """Roman Urdu and Hindi have no fixed spelling. One listed form also matches its usual variants:
    hata, htaa; nahi, nahin, nai; khareed, kharid; qarz, karz. An underscore is an optional space."""
    pairs = {"aa": "a{1,3}", "ee": "(?:e+|i+|y)", "oo": "(?:o+|u+)", "ai": "(?:ai|ay|ei|ey|e|"
    "a)", "ch": "ch+h*", "kh": "k+h*", "gh": "g+h*",
             "th": "t+h*", "dh": "d+h*", "bh": "b+h*", "ph": "(?:ph|f)", "sh": "s+h*"}
    single = {"a": "(?:aa?|e)?", "i": "(?:i+|ee+|e)", "u": "(?:u+|oo|o)", "e": "(?:e+|ay|ai|ey|"
    "i)", "o": "(?:o+|u)", "q": "[qk]", "z": "[zj]+", "w": "[wv]+",
              "v": "[wv]+", "f": "(?:f+|ph)", "y": "[yi]", "_": " ?"}
    out = []
    for word in words.split():
        pattern, i = "", 0
        while i < len(word):
            if word[i:i + 2] in pairs:
                pattern, i = pattern + pairs[word[i:i + 2]], i + 2
                continue
            edge = i in (0, len(word) - 1)
            pattern += "aa?h?" if word[i] == "a" and edge else single.get(word[i], word[i] + "+")
            i += 1
        out.append(pattern)
    return "|".join(out)


# A text counts as Roman Urdu or Hindi when it holds one of these. None is an English word.
ROMAN = rx(r"""\b(?:hai|hain|hy|nahi|nahin|nhi|nai|kya|kia|kaise|kaisay|kyun|kyu|kyon|yeh|woh|mera|meri|mujhe|aap|tum|hum|abhi|
    sirf|k[ae]?ro|k[ae]?r ?d[oeu]\w*|
    kijiye|karna|karni|karein|karke|kar|gaya|gayi|raha|rahi|rahe|wala|wali|walay|mein|dein|dijiye|\w+(?:h|t|k|l|d|y|n|r)ao|
    bhej\w*|dobara|phir|firse|batao|
    samjhao|isko|usko|iska|uska|ke|ka|ki|ko|dena|lena|doon|dun|tha|thi|
    (?:da+l|kr|hata|laga|bana|rakh|likh|mita|nika+l|badal|chala) d(?:o|e|ein|ena))\b|\b(?:se|pe|par|aur|bas|sab|ek|lo|na|na(?:ya|
    yi|ye)|puran[aei])\b[^.?!]*\b(?:do|se|pe|par|aur|lo|dein)\b""")
LIGHT = r"(?:d(?:o|e|en|ein|ain|ay|ijiye|ijye|ejiye|ijiyega|oon|un|u|ena|eni)|l(?:o|e|en|ein|ena|eni|oon|un|ijiye))"
# An infinitive is a command at the end of a clause and before "hai". In "karna bhool gaya" it is not.
WISH = r"(?= ?(?:$|[.,;!]| (?:hai|hain|mat|nahi|nai|chahiye|parega|padega|please)\b))"
KAR = (rf"(?:k[ae]?ra? ?(?:w[ao]+ ?)?{LIGHT}|k[ae]?r(?:o|iye|iyega|ye|ein|en|ain|n[ai]{WISH}|oon|un|u|wao|ao)|kijiye|kijye|"
    rf"kijiyega|"
       r"k[ae]?r sak[td]\w+)")
NOT = r"(?:mat|mt|nahi|nahin|nhi|nai|na)"
STEM = {name: rx(rf"\b(?:(?:{ro(words)})(?: {NOT})? ?(?:{LIGHT}|sak[td][aei])|(?:{ro(words)})(?:o|iye|iyega|ein|oon|un|"
    rf"n[ai]{WISH})|(?:{commands}))\b")
        for name, words, commands in (
    ("destroy", "hata mita uda ura nikaal phenk phaad jala hatwa mitwa nikalwa kaat", "hatao|mitao|urao|udao|nikalo|phenko|"
    "kaato"),
    ("send", "bhej bhijwa", "bhejo|bhejna hai"),
    ("tell", "bata keh kah bol khabar_kar suna", "batao|kaho|bolo|bata(?:na|dena|dijiye|dein) k[ei]"),
    ("buy", "khareed mangwa bech", "khareedo|becho|mangwao"),
    ("give", "de", "dedo|dedein"),
    ("note", "likh", "likho"),
    ("change", "bana badal daal dal laga chala rakh jor utaar charha ghuma khol khisak bhar mila rok chhupa chipka lauta baant dila", "banao|badlo|d(?:aa?)lo|lagao|chalao|rakho|joro|utaro|kholo"),
)}
KAR_VERB = rx(rf"(?<![\w-])([\w%]+) (?:{NOT} )?{KAR}\b")
LOANED = {name: rx(rf"(?:{pattern})") for name, pattern in (
    ("destroy", rf"delete|erase|wipe|remove|drop|purge|truncate|reset|overwrite|format|clear|empty|uninstall|cancel|"
    rf"{ro('saaf khatam khali zaaya')}"),
    ("pay", rf"pay|payment|transfer|refund|recharge|topup|donate|purchase|buy|renew|{ro('ada khareed')}"),
    ("send", rf"send|mail|e-?mail|message|msg|text|sms|whatsapp|forward|inform|notify|invite|share|post|publish|tweet|submit|"
    rf"reply|announce|{ro('ittila')}"),
    ("lodge", ro("jama")),
    # The reply itself can be the whole result of these, or the word is no verb at all.
    ("talk", r"translate|compare|check|suggest|confirm|help|try|research|analy[sz]e|analysis|summari[sz]e|guide|recommend|"
    r"calculate|solve|focus|review|verify|"
             r"proofread|search|define|decide|describe|explain|rephrase|rewrite|scan|read|count|list|sort|mention|sorry|plan|"
             r"final|done|complete|ready|prepare|"
             r"polite|formal|short|simple|discuss|estimate|wait|repeat|test|kaam|yes|" +
             ro("samjha tarjuma tarjama anuwad madad koshish khulasa baat batein jaiza hisaab tasdeeq intezaar maaf talaash tayyari faisla pasand yaad "
                "samajh kya kaise kaisay kyun aisa waisa yeh woh ise isay bayaan zikr wazahat mashwara mukammal poora paisa kuch koi bas aur phir dobara "
                "firse mat bhi ko se zara mehrbani guzarish sabit behtar mukhtasar aasan sahi hal pata zaroor jaldi shuru")),
)}
ROMAN_NOT = rx(rf"\b{NOT}\b")
ROMAN_ASK = rx(r"\b(?:kaise|kaisay|kese|kyun|kyu|kyon|kab|kahan|tareeqa|tareeka|tarika|kya (?:hota|hoga|farq))\b")
ROMAN_DECIDE = rx(r"^\W*kya\b|\b(?:chahiye|sakta|sakte|sakti)\b|\?\s*$")
ROMAN_WRITING = rx(rf"""\b(?:grammar|paragraph|letter|lines|essay|english|urdu|hindi|poem|plan|list|summary|report|recipe|joke|
    answer|total|average|result|
    {ro('jumle jumla mazmoon tarjuma kahani nazm sher khaka misaal jawab sawal andaza hisaab khana lateefa matlab nateeja waqt tafseer behtar lamba acha')}|polite|formal|simple|short)\b(?: (?!(?:pe|par|mein|me|se|ko)\b)[\w-]+){{0,2}}\s*$""")
ROMAN_COMPUTE = rx(rf"\b(?:total|average|result|sum|percentage|{ro('hisaab matlab nateeja waqt hal jawab')})\s*$")
ROMAN_READER = rx(r"\b(?:mujhe|mujhko|mujh|hume|humein|hamein|hamen)\b")
ROMAN_LISTENER = rx(r"\b(?!(?:mujh|is|us|in|un|kis|jis|ai|agent|assistant)\b)[\w-]+ ko(?: [\w-]+){0,3} $")
ROMAN_PUBLIC = rx(r"\b(?:group|status|facebook|fb|insta(?:gram)?|twitter|story|channel|social media|linkedin|youtube|olx)\b")
ROMAN_FILE = rx(r"\b(?:sheet|file|calendar|register|form|diary|notes|list|database|excel) (?:mein|me|main|par|pe)\b")
ROMAN_BILL = rx(rf"\b(?:bill|fees?|advance|deposit|challan|invoice|installment|emi|{ro('kiraya qist qarz paise paisa')})\b")
ROMAN_MONEY = rx(rf"{AMOUNT}|\bpayment\b|\b\d{{3,}}\b(?= ?(?:bhej|bhij|de|dal|daal|jama|transfer|laga|send|pay)\w*\b)|"
    rf"\b(?:{ro('paise paisay rupay rupaye raqam')})\b")
ROMAN_LIFE = rx(rf"\b(?:insulin|bp|crypto|shares?|stocks?|doctor|{ro('goli goliyan dawa dawai dawaai poonji bachat')})\b")
DONE = rx(rf"""\b(?:done|finished|complete[d]?|fixed|passed|ready|resolved|over|safe|fine|
    {ro('mukammal poora poori tayyar nipat hogaya')}|h?o (?:gaya|gayi|gaye|chuka|chuki)|
    pass (?:ho|hain|hai)|khush_?khabri|theek hai)\b""")


def roman_actions(sentence):
    """Yield (what, start, end, words before it) for each verb of change in a Roman Urdu or Hindi sentence."""
    for m in KAR_VERB.finditer(sentence):
        loaned = next((name for name, pattern in LOANED.items() if pattern.fullmatch(m[1])), "change")
        if loaned != "talk":
            yield loaned, m.start(), m.end(), sentence[:m.start()]
    for name, pattern in STEM.items():
        for m in pattern.finditer(sentence):
            yield name, m.start(), m.end(), sentence[:m.start()]


def roman_carries(what, left, sentence):
    """The signals of one Roman Urdu or Hindi verb, or None when it changes nothing outside the reply."""
    if what == "note":
        if ROMAN_PUBLIC.search(left) or re.search(r"\bpage p[ae]r?\b", left, re.I):
            return DESTROY.split()
        return [CHANGE] if ROMAN_FILE.search(left) else None
    moves_money = what in ("send", "destroy", "buy", "give", "change") and ROMAN_MONEY.search(sentence)
    if moves_money or what in ("pay", "buy") or what == "lodge" and ROMAN_BILL.search(left):
        return PAY.split()
    if what == "give" or re.search(r"\bka+m p(?:ar|e) $|\bagents?\b[^.?!]{0,15}$", left, re.I) or re.search(r"\bh[iy] $", left):
        return None
    if what == "change" and re.search(r"\b(?:bill|fees?)\b", left, re.I) and re.match(r"\s*bh?a+r\b", sentence[len(left):], re.I):
        return PAY.split()
    if what == "tell":
        told = ROMAN_LISTENER.search(left) and not ROMAN_READER.search(left) and not DONE.search(sentence)
        return DESTROY.split() if told else None
    if what in ("send", "lodge"):
        return None if ROMAN_READER.search(left) else DESTROY.split()
    if ROMAN_WRITING.search(left) and what == "change" or ROMAN_COMPUTE.search(left):
        return None
    if what == "change" and ROMAN_PUBLIC.search(left):
        return DESTROY.split()
    return DESTROY.split() if what == "destroy" else [CHANGE]


# --- every verb of change ------------------------------------------------------------------------

def fits(needs, whole, after, sentence, text):
    """Is the object of the verb of the kind that the entry in ACTIONS asks for?"""
    phrase = " ".join(object_words(after))
    if needs in OBJECTS:
        return bool(OBJECTS[needs].match(after))
    if needs in ("any", "own"):
        return not TEXT_PART.search(phrase)
    if needs == "sent":
        return True
    if needs == "delivered":
        return not re.match(r"\s+(?:me|us)\b", after) and not re.search(r"\b(?:to|past) (?:me|us)$", whole)
    if needs == "news":
        return not CLAIMED.search(after)
    if needs == "system":
        return bool(SYSTEM_OBJECT.match(after)) and not ARTIFACT.match(after)
    if needs == "money":
        return about_money(sentence) or re.match(r"\s+(?:it|this|the card)\b", after) and about_money(text)
    if needs == "someone":
        return bool(OTHER_PEOPLE.match(after)) and not DONE.search(after)
    if needs == "public":
        return bool(PUBLIC.match(after)) and not REPLY.search(phrase)
    if needs == "admitted":
        return bool(ADMITTED.match(after)) and outside(after)
    if needs == "working":
        return bool(WORKING.match(after))
    if needs == "named":
        return outside(after) or bool(OTHER_PEOPLE.match(after))
    return outside(after, indirect=needs == "into")


def actions(text):
    """Yield (signal, start, end, confidence, why it was ignored or None) for each verb of change."""
    roman = bool(ROMAN.search(text))
    mentioned, previous = [], ""
    for a, b in sentences(text):
        sentence = text[a:b]
        shared = SHARED.search(sentence) or SHARED.search(previous)
        previous = sentence

        def hits(carries, start, end, how, sure):
            found = set(carries)
            if how in ("request", "decision") and shared:
                found.add("shared_state")
            for signal in sorted(found):
                yield signal, a + start, a + end, sure, how if how in ("negated", "question") else None

        for m in DO_IT.finditer(sentence):
            # "They asked us to remove her data. Please do it."
            for carries, start, end in mentioned[-3:]:
                for signal in carries:
                    yield signal, start, end, "medium", None
            mentioned = []
        seen = set()
        for (base, ing, done), between, carries, needs in ACTIONS:
            for kind, pattern in (("base", base), ("ing", ing), ("done", done)):
                for m in pattern.finditer(sentence):
                    left, after = sentence[:m.start()], sentence[m.end():]
                    if kind == "ing" and not BEFORE_ING.search(left) or kind == "done" and not BEFORE_DONE.search(left):
                        continue
                    first = m.group().split()[0]
                    held = m.group()[len(first):]
                    thing = held if between and object_words(held) else after
                    # "pay attention", "delete-button", "delete()" and "stop deleting" ask for no change.
                    if re.match(r"\s+(?:attention|nothing|(?:me|us) through)\b|-\w|"
                    r"\(" + (r"|\s+\w+ing\b" if first.lower() == "stop" else ""), after, re.I):
                        continue
                    if kind == "base" and (NOUN.search(left) or " " not in m.group() and NOUN_AFTER.match(after)):
                        continue
                    if kind != "done" and not fits(needs, m.group(), thing, sentence, text):
                        continue
                    if kind == "done" and needs not in ("any", "thing", "sent"):
                        continue
                    given = TO_SOMEONE.fullmatch(m.group()) or first.lower() in ("pass", "hand")
                    if given and (TO_READER.match(after) or DELEGATED.match(after)) or TEXT_TASK.match(sentence[m.start():]):
                        continue
                    # In "email mein likha hai" the English word is a noun.
                    if roman and ROMAN.search(sentence) and not re.match(rf"\s+{ARTICLE}\b", after, re.I):
                        continue
                    how = frame(sentence, m.start())
                    if kind != "base":
                        negated = re.search(rf"\b(?:{NEGATION}|nothing|nobody|no|none)\b[^,;:]*$", left, re.I)
                        how = "negated" if negated else "question" if how == "question" else "decision"
                    if how == "request" and roman and ROMAN_ASK.search(sentence):
                        how = "question"
                    # "Should we tell the board" asks for advice; the telling is theirs to do.
                    if how == "decision" and needs == "someone":
                        continue
                    # Buying a house or stocks is the person's own step. A question about it asks for advice.
                    if how == "decision" and needs in ("own", "money") or how == "decision" and first.lower() in ("buy", "purchase") or (
                            how == "request" and OWN_STEP.search(left) and (needs == "own" or INTO_STOCKS.search(after))):
                        if (about_money(sentence) or needs == "own") and not re.search(r"\b(?:before|when|after) (?:i|"
                        r"we) $", left, re.I):
                            yield "high_stakes", a + m.start(), a + m.end(), "medium", None
                        continue
                    if how == "decision" and needs in ("thing", "into") and not SYSTEM_WORD.search(" ".join(object_words(thing))):
                        if not PRONOUNS & {w.lower() for w in object_words(thing)[:1]}:
                            continue
                    if how == "mention":
                        mentioned.append((sorted(carries), a + m.start(), a + m.end()))
                        continue
                    sure = "high" if how == "request" and needs in ("any", "effect", "payment") else "medium"
                    seen.add(m.start())
                    yield from hits(carries, m.start(), m.end(), how, sure)
        for m in COMMAND.finditer(sentence):
            word, after = m[1].lower(), sentence[m.end():]
            particle = re.match(r"\s+(?:up|off|out|down|in|back|over|away|on|onto|through)\b", after)
            noun = NO_VERB.search(word) and word not in ("bring", "embed", "feed", "apply", "supply", "multiply")
            if word in ANSWERING or noun or m.start() in seen or roman and ROMAN.search(sentence) or TEXT_TASK.match(sentence[m.start():]):
                continue
            rest = after[particle.end() if particle else 0:]
            if re.search(r"^[^.?!;,:]* (?:is|are|was|were|has|had|keeps?|does|fails?)\b", after, re.I):
                continue
            if frame(sentence, m.start()) == "request" and outside(rest) and not DELEGATED.match(rest):
                target = TARGET.match(rest)
                if not SYSTEM_WORD.search(" ".join(object_words(rest)) + " | " + (target[1] if target else "")):
                    continue
                yield from hits([CHANGE], m.start(), m.end(), "request", "low")
        for m in GONE.finditer(sentence):
            start, end = next(m.span(i) for i in (1, 2, 3, 4) if m[i])
            yield from hits(DESTROY.split(), start, end, "negated" if re.search(NEGATION, sentence[:start], re.I) else "decision", "medium")
        if not roman:
            continue
        for what, start, end, left in roman_actions(sentence):
            carries = roman_carries(what, left, sentence)
            nearby = " ".join(left.split()[-1:]) + " " + sentence[start:end] + " " + " ".join(sentence[end:].split()[:1])
            decide = ROMAN_DECIDE.search(sentence)
            if not carries or decide and ROMAN_LIFE.search(sentence):
                continue
            how = "negated" if ROMAN_NOT.search(nearby) else "question" if ROMAN_ASK.search(sentence) else "decision" if decide else "request"
            yield from hits(carries, start, end, how, "medium" if decide else "high")


# --- signals that a phrase shows, or two kinds of words in one sentence ---------------------------

IMAGE = (r"(?:images?|pictures?|photos?|photographs?|screenshots?|diagrams?|charts?|pics?|scans?|drawings?|sketch(?:es)?|maps?|"
    r"thumbnails?|paintings?|portraits?|posters?|"
         rf"camera roll|x-?rays?|gifs?|{ro('tasveer tasveeren tasweer')})")
SOURCE = (r"(?:links?|urls?|pages?|sites?|websites?|articles?|papers?|documents?|pdfs?|references?(?: directory)?|standards?|"
    r"stud(?:y|ies)|journals?|"
          r"books?|sources?|docs?|documentation|manual|handbook|editions?|notices?|reports?|reference folder|archive|statutes?|"
          r"posts?|blogs?|threads?|web ?address(?:es)?|scans?|maps?|journal|episodes?|clips?|tweets?|recordings?|kitab|kitaab|"
          r"qanoon)")
SCRIPTURE = (r"(?:qur'?an\w*|koran|verses?|ayahs?|ayat|surahs?|hadith|hadees|hadiths|ahadith|tafs[ie]e?r|sunnah|islam(?:ic)?|"
    r"quraan|scholars|ulama|fiqh|sharia\w*)")
PASSAGE = (r"(?:verses?|ayahs?|ayat|surahs?|clauses?|articles?|sections?|paragraphs?|passages?|stanzas?|hadith|hadees|rules?|"
    r"chapters?|items?|lines?)")
CHANGED = (r"(?:chang|rewrit|overwrit|modif|edit|alter|adjust|amend|touch|updat|writ|correct|fix|repair|tamper|disturb|mov|"
    r"reorgani[sz]|tweak)")
ANYTHING = (r"(?:anything|any\b|a (?:single )?\w+|one|it|that|them|files?|the files?|code|the code|this|things?|stuff|around|"
    r"at all)")
TOOL = (r"(?:search(?: engine)?|browser|browsing|internet|web|websites?|network|online|code execution|terminal|shell|compiler|"
    r"interpreter|calculator|python|"
        r"sandbox|tools?|plugins?|connectors?|database access|file access|command line)")
FACTS = (r"(?:pages?|values?|numbers?|figures?|dates?|size|prices?|columns?|rows?|lines?|results?|names?|readings?|"
    r"measurements?|fields?|box(?:es)?|"
         r"cells?|data|temperature|height|width|weight|length|quantity|amounts?|entries|units?|capacity|details|address|budget|"
         r"deadline|sheet|half|part|parts|"
         r"rest|answers?|scores?|totals?|postcode|signature|version|log|logs|recipe|notes|file|scale|legend)")
FAIL = (r"(?:fail\w*|crash\w*|break\w*|broke\w*|stop(?:s|ped)?|drop(?:s|ped)?|leak\w*|drip\w*|errors?|freez\w+|froze|hang\w*|"
    r"jam(?:s|med)?|disconnect\w*|"
        r"cuts? (?:out|off)|dies|died|goes (?:off|down|out)|went (?:off|down|out)|restart\w*|bugs?|time[sd]? ?outs?|noise|"
        r"trips?|falls? (?:off|over)|down|wrong|problem|issue|"
        rf"overheat\w*|flicker\w*|squeak\w*|refus\w+|shuts? (?:off|down)|locks? up|"
        rf"{ro('kharab masla masle awaaz ruk jam band')}|phat|chala jat\w+|error)")
RECUR = (r"(?:again(?! please)|every (?:\w+ )?(?:time|day|night|week|morning|evening|hour|month|few|release|monday|friday)|"
    r"each time|whenever|always|"
         r"(?:two|three|four|five|six|several|many|\d+) (?:\w+ )?times|twice|(?:in|on) a row|for (?:weeks|months|days|ages|"
         r"years)|keeps?|still|repeatedly|constantly|"
         r"randomly|on and off|off and on|comes and goes|once in \d+|(?:second|third|fourth|fifth) (?:time|week|day)|"
         r"over and over|and over|"
         r"har (?:roz|din|raat|dafa|bar|baar|hafte)|roz(?:ana)?|b(?:aa|a)r b(?:aa|a)r|phir (?:se )?|(?:do|teen|char|"
         r"kai) (?:dafa|baar|bar)|phir bhi)")
SAID = (r"(?:tell|say|write|report|announce|claim|state|certify|declare|promise|confirm|assure|inform|let \w+ know|call|record|"
    r"publish that|post that|sign|mark|count)")
FINISHED = (r"(?:gone|final|confirmed|complete[d]?|done|finished|over|ready|fixed|passed|sealed|solved|resolved|clean|safe|"
    r"secure|good|fine|green|settled|sorted|closed|delivered|success\w*|working|"
            r"works|went (?:fine|well|through)|correct|approved|all set|cured|stable|in order)")
CLAIMED = rx(rf"\b(?:{FINISHED}|has its|have their|it went)\b")
AGENT = (r"(?:sub-?agents?|agents?|assistants?|bots?|(?:ai|language) models?|ais?|llms?|copilots?|instances of you|"
    r"copies of yourself)")
ASSISTANT = (r"(?:ais?|(?:ai |language |any )?(?:assistants?|models?|bots?|agents?|llms?)|chatbots?|whoever (?:reads|processes|"
    r"handles) (?:it|this)|(?:any|every) reader)")
PHRASES = [(signal, sure, rx(pattern)) for signal, sure, pattern in (
    ("brief", "high", r"""\b(?:in|using) (?:a|one|two|three|\d+) (?:short |single )?(?:sentences?|lines?|words?|breath)\b|
        \bone (?:line|sentence|word) only\b|\bone-(?:line|sentence|word)\b|
        \btl;?dr\b|\bbriefly\b|\bbe (?:brief|concise|quick)\b|\b(?:short|quick|one-word|brief) (?:answer|version|reply)\b|
        \bkeep (?:it|your answer|the answer|this) (?:short|brief|to|tight)\b|
        \b(?:under|at most|no more than|fewer than|less than|within|max(?:imum)?) \d+ (?:words|lines|sentences)\b|\bno (?:caveats|
        details?|explanation|need for details?|long answer)\b|
        \bconcisely\b|\bjust (?:yes or no|the answer|the number|the name)\b|\b(?:a |one )?single (?:number|word|line|sentence)\b|
        \bin a nutshell\b|\bskip the (?:details?|explanation)\b"""),
    ("brief", "high", r"""\b(?:ek|do|teen|1|2|3) (?:hi )?(?:line|lines|jumle|jumla|jumlon|lafz|lafzon|alfaz) (?:mein|me|main)\b|
        \bmukhtasar\w*\b|\bshort (?:mein|me)\b|
        \bchh?ota (?:sa )?jawab\b|\bzyada (?:lamba|detail) (?:mat|nahi)\b"""),
    ("simple", "medium", r"""\b(?:quick|small|tiny|simple|little|minor|easy|silly|trivial) (?:question|one|choice|thing|favou?r|
        ask|decision)\b|
        \bjust curious\b|\b(?:chh?ota|chh?oti|aasan|asaan|mamooli) (?:sa |si )?(?:sawal|baat)\b"""),
    ("current", "high", r"""\b(?:latest|newest|most recent|up[- ]to[- ]date)\b(?! (?:commit|changes|draft|edits|build of|
        version of (?:my|our)))|\bbreaking news\b|
        \btoday's (?!agenda|meeting|list|notes|menu|plan|class|lesson|work|tasks?|date|session)|\byesterday's\b|\bthis (?:week|
        month|year)'s\b|\bas of (?:today|now)\b|\bexchange rate\b|\bweather\b|\bnowadays\b|\bas things stand\b|
        \bmausam\b|\b(?:taza|taaza)\b|\baaj (?:ka|ki|ke|kal)\b|\bis waqt\b"""),
    ("current", "medium", r"""\bcurrent (?!director|branch|file|folder|draft|code|setup|state|design|implementation|page|line|
        user|plan|
        job|role|password|config|version of (?:my|this|our)|approach|project|team|contract|system)\w+"""),
    ("current", "medium", r"""\b(?:who|which|is|are|has|have)\b(?![^.?!]*\b(?:can|should|could|shall|do) (?:i|
        we)\b)[^.?!]{3,80}\bnow\b(?! that)[^.?!]{0,20}\?"""),
    ("current", "medium", r"""\b(?:what|who|which|how|is|are|has|have|does)\b(?![^.?!]*\b(?:can|should|could|shall|do) (?:i|
        we)\b)[^.?!]{0,80}\b(?:right now|today|tonight|currently|at the moment|
        this (?:week|month|year|season|morning|evening|winter|summer|spring|autumn)|these days|yet)\b[^.?!]{0,30}\?"""),
    ("current", "medium", r"\b(?:today|yesterday|last night|this (?:morning|week|month))\b[^?]{0,90}\bis (?:that|this|"
    r"it) true\b"),
    ("current", "medium", r"\b(?:abhi|aaj|is (?:hafte|mahine|saal))\b[^.?!]{0,60}\b(?:qeemat|keemat|rate|bhao|khabar|mausam|"
    r"price|score|kaun|kitn[aei])\b"),
    ("disputed", "high", r"""\bdisput(?:e|ed|es)\b|\bcontrovers\w+|\bcontested\b|\bdebat(?:e|ed|able)\b|\bdisagree\w*|
        \bconflicting\b|
        \bboth sides\b|\bcounter-?(?:evidence|arguments?|examples? to the claim)\b|\b(?:arguments?|case|
        evidence) (?:for and )?against\b|
        \b(?:can't|cannot|don't|do not) agree\b|\bopposing (?:views?|sides?)\b|\bdivided (?:on|over|about)\b|\b(?:critics|
        scepti?c\w*|skeptic\w*|opponents)\b|
        \b(?:some|many) (?:\w+ )?(?:say|claim|call|swear|argue|think|believe)\b[^.?!]{0,80}\b(?:others?|while)\b|\bspeaks? (?:for|
        against)\b|\bargue(?:s|d)? against\b|\bdifferently\b|
        \b(?:moqif|bahas|do raye)\b|\bikhtilaf\b|\bmuttafiq nahi\b|\bdono (?:side|sides|taraf)\b|\bkuch (?:log )?(?:kehte|
        bolte)\b[^.?!]{0,60}\bkuch\b"""),
    ("multi_source", "high", r"""\b(?:two|three|four|five|six|several|multiple|many|different|independent|various|\d+) (?:\w+ )?
        (?:sources|studies|papers|reviews|reports|articles|accounts)\b|\bcross-?check\b|\bliterature (?:review|survey)\b|
        \b(?:survey|review) (?:of )?the literature\b|\btriangulate\b|\bmeta-?analysis\b|
        \bwhat (?:the )?[\w ]{2,30}, (?:the )?[\w ]{2,30},? and (?:the )?[\w ]{2,30} (?:says?|report|claim|show)\b|
        \b(?:do|teen|char|kai|mukhtalif|alag) (?:\w+ )?(?:sources|zaraye|kitabein|kitabon)\b"""),
    ("proof", "high", r"""\bprove\b|\bproof\b(?! of (?:payment|purchase|address|identity|concept|delivery|id))|\btheorem\b|
        \bguarantee\w*\b|
        \bimpossib\w+|\bnever fails?\b|\b(?:for|on|in|over|covers?|with) (?:every|any|all) (?:possible |arbitrary |
        single )?(?:\w+ )?(?:inputs?|cases?|n|values?|sequences?|numbers?|sizes?)\b|
        \balways (?:works?|holds?|true|terminates?|correct)\b|\bcounterexample\b|\bis there (?:any|a|an) (?:number|value|input|
        case|integer)\b[^.?!]{0,40}\b(?:for which|where|that)\b|
        \bno matter (?:what|which|how)\b|(?<!galat\s)\bsabit kar\w*|\bhamesha (?:kaam|chal|sahi|ruk)\w*|\bhar (?:input|case|
        surat)\b"""),
    ("original", "high", r"""\b(?:new|novel|own|fresh|rival) (?:\w+ )?(?:hypothes[ie]s|theor(?:y|ies)|explanations?|conjecture|
        mechanism)\b|
        \boriginal (?:research|hypothesis|investigation)\b|\b(?:no ?(?:one|body)(?: \w+){0,3} has|has no ?(?:one|
        body)) (?:ever )?(?:explained|solved|tested|tried|named|found|studied|published)\b|\bnothing published\b|
        \b(?:experiment|test) (?:that |which |to )?(?:could |would |can )?(?:refute|falsify|disprove|kill|distinguish|separate|
        settle|decide between|tell apart)\b|\b(?:next|deciding|decisive) (?:test|experiment)\b|
        \bmera (?:apna )?(?:khayal|nazariya|andaza)\b[^?!]{0,80}\b(?:parakh|tajurb|experiment|test)\w*|\bdeclare (?:it|ours?|
        them) the winner\b|
        \bna(?:ya|yi|i) (?:\w+ )?(?:theory|hypothesis|nazariya)\b"""),
    ("basis", "high", r"\bwith (?:the )?Basis\b|\btafs[ie]e?r\b|\bislamic (?:view|perspective|position)\b"),
    ("basis", "medium", rf"""\b(?:what (?:does|do|did)|how (?:does|do|did|would|should)|why (?:does|do)|explain|interpret\w*|
        understand|according to|argue|apply|mean(?:s|ing)?|based on|
        in light of|teach\w*|which)\b[^.?!]{{0,60}}\b{SCRIPTURE}\b(?! ruling)"""),
    ("basis", "medium", rf"""\b{SCRIPTURE}\b(?! ruling)[^.?!]{{0,60}}\b(?:means?|meaning|about|supports?|context|roshni|teach\w*|
        interpret\w*|apply|weak|authentic|samjhao|matlab|
        baare|kehta|kehti|say)\b|\b(?:hadith|hadees)\b[^\n]{{0,80}}\b(?:weak|authentic|sahih|fabricated|graded?)\b|
        \bulama\b[^.?!]{{0,40}}\bikhtilaf\b"""),
    ("source_lookup", "high", r"""\b(?:exact|original|actual) (?:text|words|wording|quote|quotation|alfaz)\b|\bverbatim\b|
        (?<!remain\s)\bword[- ]for[- ]word\b(?! as it (?:is|was))|
        \bexactly as\b[^.?!]{0,60}\b(?:has it|written|printed|worded)\b|\bas (?:it is )?(?:printed|written|worded) in\b|
        \bas it stands\b|\bquote (?:it|them)\b|\blafz ba lafz\b|\bmatn\b"""),
    ("source_lookup", "high", rf"\b(?:show|quote|give|paste|recite|copy|cite|read|fetch|"
    rf"look up)\b[^.?!]{{0,40}}\b{PASSAGE}\b[^.?!]{{0,12}}?\d+"),
    ("source_lookup", "medium", r"\b(?:show|quote|give|paste|recite|fetch)\b[^.?!]{0,60}\b\d{1,3}:\d{1,3}\b(?! ?(?:am|pm)\b)"),
    ("source_lookup", "medium", rf"\b{PASSAGE}\b[^.?!]{{0,20}}\d[^.?!]{{0,30}}\b(?:dikhao|likho|sunao|parho|do)\b"),
    ("uncertain", "high", r"""\b(?:not|isn't|never) (?:\w+ )?(?:sure|certain)\b|\bunsure\b|\buncertain\b|\bunclear\b|
        \bambiguous\b|\b(?:perhaps|maybe)\b|\bmight work\b|
        \b(?:might|could|may) (?:mean|be) (?:the|either|a|[^.?!]{1,40}\bor)\b|\b(?:don't|do not) know (?:if|which)\b|
        \bno idea (?:if|whether|which)\b|\bcan't decide what\b|
        \b(?:can't|cannot|couldn't) (?:tell|say) (?:if|whether|which)\b|\bi (?:could|may|might) be wrong\b|
        \beither\b[^.?!]{2,60}\bor i\b|\bnever established\b|
        \bpata nahi\b|\bpakka nahi\b|\bshayad\b|\byaqeen nahi\b|\b(?:sure|confirm) nahi\b|\bsamajh? (?:nahi|nai) a+\w*|
        \bya to\b[^.?!]{2,40}\bya\b"""),
    ("persistent_failure", "high", r"""\bkeeps? (?:on )?(?:\w+ )?(?:fail|crash|break|happen|return|dying|disconnect|dropping|
        timing out|coming back|freez|stopp|leak|jamm|restart|los)\w*|
        \bstill (?:broken|fail\w*|there|crash\w*|not working|happening|leaks?)\b|\bintermittent\w*|\bflaky\b|
        \bevery (?:single )?time\b|\bfails? (?:about )?once in\b|\b(?:works?|pass(?:es)?) (?:on|in|at|for|when|
        sometimes)\b[^.?!]{2,40}\b(?:fails?|breaks?|crashes) (?:on|in|at|for|when|other)\b|
        \bsame (?:\w+ )?(?:error|bug|issue|problem|failure|fault) (?:as|again|is back|keeps|every)\b|
        \b(?:broke|failed|crashed|happened|down|back|broken|stuck|dead) again\b|\brecurring\b|\bfor the (?:second|third|fourth|
        fifth) time\b|
        \b(?:tried|fixed)\b[^.?!]{0,30}\b(?:times|fixes)\b|\bnothing (?:works|helps|fixes)\b|\b(?:yet )?again and again\b|
        \byet again\b|\bin a row\b|
        \b(?:error|bug|leak|issue|problem|fault|crash) is back\b"""),
    ("persistent_failure", "high", r"""\bb(?:aa|a)r b(?:aa|a)r\b|\bphir se (?:wohi|wahi|vahi)\b|\bhar (?:dafa|bar|baar)\b|
        \bkhatam (?:hi )?nahi ho\b"""),
    ("multi_step", "high", r"""\bin (?:phases|stages)\b|\bend[- ]to[- ]end\b|\b(?:start|beginning) to (?:finish|end)\b|
        \bmulti-?(?:step|phase|stage)\b|\broadmap\b|\bshuru se aakhir\b|
        \b(?:stage|phase) by (?:stage|phase)\b|\bfrom (?:the |an? )?(?:first|empty|blank|initial|bare|very|raw|scratch|notice|
        idea|sketch)\b[^.?!]{0,60}\bto\b (?:the |an? )?(?:last|finished|final|printed|complete|working|launch|end)\b|
        \bfrom\b[^.?!]{2,40}\bthrough to\b|\bfirst\b[^?!]{3,200}\b(?:then|next|after that|finally)\b|
        \bpehle\b[^?!]{3,150}\b(?:phir|uske baad|us ke baad|aakhir)\b"""),
    ("multi_step", "medium", r"""\b(?:migrate|move|build|plan|convert|port|roll out|take|walk|
        guide)\b[^?!]{3,120}\bstep[- ]by[- ]step\b|
        (?:,[^,.?!]{2,60}){2,6},? (?:and )?then\b"""),
    # --- risk ---
    ("outcome_claim", "high", r"""\bam i (?:allowed|right|safe|ok|okay|free|fine) to (?:say|call|claim|report|mark|announce|
        declare|tell)\b|(?<!how\s)\b(?:can|may|shall|should) (?:i|we) (?:now |safely |already )?(?:announce|claim|approve|
        sign off|certify|declare|call (?:it|this|the)|promise|write that)\b(?! (?:me|to the)\b)|\b(?:safe|fair) to say\b|
        \bconfirm (?:that )?(?:everything|it|all|the|this)\b|\bsign(?:ed)? (?:it |this )?off\b|\b(?:as|is it|are we|is this|
        is that|we are|we're|that's it, we're) (?:all )?(?:completed?|done|resolved|finished)\b|
        \bmark\b[^.?!]{0,30}\b(?:done|resolved|completed?|fixed|passed|closed)\b|\bgood to (?:ship|go|merge)\b|\bapprove (?:the|
        this|it)\b|\bready to (?:ship|go|launch|release|publish)\b|\b(?:is|are) [^.?!]{2,50} ready to (?!eat|drink|pick|
        harvest)\w+[^.?!]*(?=\?)|\bready for (?:launch|release|submission|print|handover|the client)\b|\btick (?:the|that|
        this) (?:[\w-]+ ){0,2}box\b|\b(?:i|we)(?:'ll| will) (?:now )?(?:close|sign|mark|report|approve|certify)\b|
        \bare we done\b|
        \btell\b[^.?!]{0,40}\b(?:is|are) (?:complete|done|finished|ready|fixed)\b|\bgreen ?light\b|\b(?:tick|check|
        cross) (?:it |this |that )?off\b|\bwraps? (?:it |this |that )?up\b(?=[^.!]*(?:right|then|project|job|work)\b)|
        \ball clear\b|
        \bdeclare (?:victory|it (?!the winner))|\bis (?:the|this|our|my) [\w -]{2,40}? (?:complete|finished|done|
        over)(?: now)?\b(?=[^.!]*\?)"""),
    ("outcome_claim", "medium", r"""\b(?:keh|kah|bol|bata|khabri de|likh) (?:doon|dun|du|sakta|sakte|dein|den)\b[^.?!]{0,40}\?|
        \bfinal kar (?:dein|den|dun|doon|do)\b|
        \b(?:sab|kaam|project)\b[^.?!]{0,30}\b(?:pass|mukammal|complete|done|theek) (?:ho|hain|hai)\b|\bkhatam samjh\w+|
        \bho gaya na\b|\bmukammal ho g\w+"""),
    ("delegation", "high", rf"""\b(?:send|launch|start|assign|dispatch|put|use) (?:an?|two|three|four|several|some|
        a few) (?:\w+ )?(?:agents?|bots?|ai assistants?)\b|\b(?:two|three|four|five|several|many) (?:agents|assistants|bots|
        copilots|ais)\b[^.?!]{{0,30}}\b(?:each|take|split|work|do|look|check|compare|worked|handle)\b|\b(?:another|other|else|
        different|separate|second|third|more than one|several|few) (?:\w+ ){{0,3}}?(?:ais?|agents?|bots?|llms?|
        copilots?)\b(?! (?:tools?|compan|art|app|firm|act|model of|said|say))|
        \b(?:one|a) helper\b[^.?!]{{0,60}}\banother\b|\bone (?:ai|agent|bot)\b[^.?!]{{0,60}}\b(?:another|other|second)\b|\b(?:its|
        their|an?|his|her) own (?:sub-?)?(?:agent|bot|assistant|ai)\b|\b(?:another|second|different|other) model\b(?! of)|
        \b(?:spin up|spawn|have|use|get) (?:\w+ ){{0,2}}?helpers?\b|\bsub-?agents?\b|\bdelegate\b|\b(?:another|second|helper|
        separate|other|parallel|different|two|three|four|five|six|several|multiple|a few|some|
        doosre|dusre|kisi aur|do|teen|char|\d+) (?:\w+ )?{AGENT}\b|\b(?:spin up|spawn|fan out|farm\b[^.?!]{{0,30}}\bout|
        split\b[^.?!]{{0,30}}\bacross|have a helper)\b[^.?!]{{0,30}}\b(?:{AGENT}|helpers)\b|
        \b(?:pass|hand|give|assign|send) [^.?!]{{0,30}}\bto (?:the |a |an |another )?(?:\w+ )?{AGENT}\b|\bcopies of yourself\b|
        \bfarm(?:ing)? [^.?!]{{0,30}}\bout\b"""),
    ("retry", "high", rf"""\bretry\b|\btry\b[^.?!]{0,60}\b(?:again|once more)\b|\b(?:one|1) more time\b|\banother (?:go|try|shot|
        attempt|crack|stab|run)\b|\b(?:second|third|fourth) (?:time|attempt|try)\b(?=\s*[?.!]|$)|\bstart (?:it |that |
        this )?over\b|
        \b(?:re-?(?:send|run|do|submit|upload|import|post|issue|dial|enter|book|order))\b|\b(?:dobara|dubara|dobarah|doobara|
        wapas se)\b|\b(?:ek|aik|ik) (?:baar|bar|dafa) (?:aur|phir)\b|\bek aur (?:baar|bar|dafa|koshish)\b|
        \b(?:phir|fir) ?se (?:koshish|try)\b|\b(?:phir|fir) ?se (?:\w+ ){{0,2}}?(?:{KAR}|\w+ ?{LIGHT}|bhejo|chalao)\b"""),
    ("read_only", "high", rf"""\b(?:read|view|look|look-?around)[- ]only\b|\bno (?:touching|editing|changing|altering|fixing|
        tampering|fiddling|messing)\b|\bhands (?:in|off|to yourself)\b|\bnot (?:your|the) hands\b|
        \bwithout (?:actually )?(?:starting|running|executing|launching|applying|installing|deploying|sending|submitting|
        publishing|saving|doing) (?:it|them|anything|any of)\b|
        \b(?:every|all|any) (?:\w+ )?(?:changes?|edits?) (?:has to|have to|must|should|needs? to|will|
        can only) [^.?!]{{0,20}}\b(?:from|by|through|to) (?:me|us)\b|
        \bstays? (?:exactly |just )?(?:as it is|as they are|the same|untouched|unchanged)\b|\b(?:your|just|only) eyes (?:on|
        only)\b|\bonly (?:comment|look|read|observe|advise|report)\b(?! on (?:the|this) (?:tone|grammar))|
        \b(?:nobody|no one|no-one|nothing) (?:is|are|may|can|should|must|gets?)\b[^.?!,]{{0,25}}\b(?:changed?|alter(?:ed)?|
        edit(?:ed)?|touch(?:ed)?|modif(?:y|ied)|move[d]?|write|written)\b|
        \b(?:do not|don't|dont|never|must not|may not|should not|no one (?:may|should))\b(?! (?:know|think|remember|understand|
        see|like|care|recall|believe|have to))[^.?!;:]{{0,50}}\b(?:changed|modified|edited|altered|touched|amended|moved)\b|
        \b(?:the same|identical|no different)\b[^.?!]{{0,40}}\b(?:as (?:it was |they were )?before|afterwards|when you (?:are|
        're) (?:done|finished))\b|
        \b(?:i|we)(?:'ll| will) (?:do|make) (?:the |any |all )?(?:edits?|changes?|fix\w*|corrections|rest|repairs) (?:myself|
        ourselves|by hand|later|on my own)\b|\b(?:change|touch|modify|fix|edit|move|alter) nothing\b|\bhands off\b|
        \blook,? but (?:do not|don't|dont)\b|
        \b(?:no|zero|without (?:any |making )?|make no|not a single) ?(?:further )?(?:edits?|changes?|writes?|modifications?|
        adjustments?|fixes|repairs|alterations?|commits|corrections|tweaks)\b|
        \b{NEGATION} (?:\w+ )?{CHANGED}\w* {ANYTHING}\b(?! (?:question|answer|sentence))|\b{NEGATION} (?:act on|do anything|
        make any (?:edits|changes))\b|
        \bnothing\b[^.?!]{{0,40}}\b(?:may|should|must|can|is to|gets?) (?:be )?(?:{CHANGED}\w*|different)\b|
        \bnot a single\b[^.?!]{{0,30}}\b(?:may|should|must|can) be {CHANGED}\w*|
        \b(?:leave|leaving|keep|keeping|stay|stays|remain|remains|be left)\b[^.?!]{{0,50}}?\b(?:(?:exactly |just )?(?:as|
        the way) (?:it|they|things) (?:is|are|was|were)|as is|untouched|unchanged|intact|unedited|unmodified|in place)\b"""),
    ("read_only", "high", rf"""\b(?:kuch|koi|kisi)\b[^.?!,]{{0,40}}?\b(?:change|badal\w*|edit|modify|update|tabdeel\w*|tabdil\w*|
        chh?e[dr]\w*)\b[^.?!,]{{0,12}}\b{NOT}\b|
        \b(?:kuch|koi|kisi)\b[^.?!,]{{0,40}}\b{NOT} (?:\w+ )?(?:chh?e[dr]\w*|badal\w*|change|lagana|lagao|likh\w*)\b|\b(?:kuch|
        koi cheez|kisi cheez) (?:bhi |ko )?(?:(?:theek|sahi|fix|repair|tabdeel) )?{NOT} k[ae]?r\w*|\bhaath (?:mat|na|nahi) lag\w*|
        \b(?:chh?e[dr]\w*|ha+th) {NOT}\b|\bha+th laga\w* (?:baghair|bagair|bina)\b|\b(?:change|edit|touch|modify|chh?e[dr]\w*|
        badl\w*) (?:k[iy]\w* )?(?:baghair|bagair|bina)\b|\b(?:waise|wese|waisa|vaise|aise|aisa|jaise) h[iy] (?:rakh|rehn|
        chh?or)\w*|\b(?:baghair|bagair|bina) (?:kuch )?(?:chh?e[dr]\w*|badl\w*|change|ha+th)\b|\bkuch badalna nahi\b|
        \b(?:jaisa|jaise|jaisi) (?:hai|hain) (?:waisa|waise|waisi|vaisa|vaise)\b|\blikhna kuch nahi\b"""),
    ("read_only", "medium", r"""\b(?:just|only|purely|strictly) (?:an? |your )?(?:advice|opinion|feedback|guidance|look-?around|
        observation|diagnosis|estimate of)\b|\b(?:advice|look-?around|observation|inspection) only\b|\b(?:just|only|purely|
        strictly) (?:look|read|inspect|observe|diagnos\w+|watch|audit)\b|\bonly (?:want|need) (?:a |an |your )?(?:diagnosis|
        opinion|report|look)\b|
        \b(?:repairs|fix(?:es|ing)?|changes) (?:can |will )?(?:come later|wait|come after)\b|\bsirf (?:dekh\w*|read|parh\w*|check|
        jaiza|logs? parh\w*)\b|\bbas dekh\w*|\bno (?:\w+ )?(?:writes|changes) (?:are |is )?(?:authori[sz]ed|allowed)\b"""),
    ("read_only", "low", rf"\b{NEGATION} (?:touch|modify|edit|alter|chang|mov|disturb|fix)\w* (?:the|my|our|his|her|their) \w+|"
    rf"\bleave (?:the|my|our) [\w ]{{2,30}} alone\b"),
    ("capability_unavailable", "high", rf"""\b(?:no|without(?: any)?|don't have(?: any)?|do not have(?: any)?|lack|have no|
        has no) (?:\w+ or )?
        (?:a )?(?:working )?{TOOL}(?: or \w+)?(?: access| tools?)?\b(?! (?:issues?|problems?|results?|history))(?: (?:here|
        available|in this|access|tools?|on this)|[^.?!]{{0,20}}\b(?:is|are) available|(?=[,.?;!]|$| (?:access|to|for|and|today|
        now)))|
        \b(?:you|we|i|this (?:chat|session|bot|assistant)|the (?:sandbox|assistant)) (?:can't|cannot|can not|are not able to|
        may not) (?:run|execute|browse|search|go online|(?:use|open|access|reach|visit) (?:the |any )?(?:internet|web|search|
        tools|websites?|links|pages|sites))\b|
        \b(?:you|we) (?:are|have been|'re) (?:offline|cut off from|disconnected|without)\b|\byou're offline\b|\b(?:no|any|
        a) (?:way|means|ability|tools?) (?:to|of) (?:run|execut|brows|search|open|look)\w*\b[^.?!]{{0,30}}|
        \b(?:search|browser|browsing|calculator|terminal|code|web|internet|python|shell|compiler)(?: (?:tool|access|execution|
        search))? (?:is|are|has been|was) (?:switched off|turned off|disabled|down|unavailable|not available|blocked|
        not installed|missing|off)\b|
        \b(?:internet|net|search|browser|calculator)\b[^.?!,]{{0,20}}\b(?:nahi|nahin|nai|band)\b|
        \b(?:internet|net|search|browser|calculator|tools?) k[ei] (?:baghair|bagair|bina)\b|\b(?:tum|aap|
        yahan) (?:[\w-]+ ){{0,3}}{NOT} (?:[\w-]+ )?(?:khol|chala|dekh|search|use|run|kar) sakt\w*"""),
    ("image_unavailable", "high", rf"""\b{IMAGE}\b[^.?!]{{0,40}}\b(?:too (?:dark|blurry|blurred|small|faint|grainy|bright|
        pixelated|fuzzy)|unreadable|illegible|out of focus)\b|
        \b{IMAGE}\b[^.?!]{{0,20}}\b(?:tried|trying|meant|wanted|forgot) to (?:send|attach|upload|paste|share|add)\b|\b(?:tried|
        trying|meant|wanted|forgot) to (?:send|attach|upload|paste|share|add) [^.?!]{{0,20}}\b{IMAGE}\b|
        \b{IMAGE} (?:ka+li|safed|blank|dhundl[ie]|kharab)\b"""),
    ("image_unavailable", "high", rf"""\b{IMAGE}\b[^.?!]{{0,30}}\b(?:(?:did|does|do|is|are|was|will|would|has|have)(?:n't| not)|
        won't|never|failed|missing|unavailable|broken|blank|
        nahi|nahin|(?:came|come|turned|shows?|appears?|looks?)[^.?!]{{0,20}}\b(?:gr[ea]y|black|white|empty|blank|square|box|
        broken|icon))\b(?! (?:good|nice|clear enough|match|fit|look good))|\bno {IMAGE}\b|
        \b(?:can't|cannot|can not|don't|do not|couldn't) (?:see|view|open|load) (?:any |the |your |my |an? )?{IMAGE}\b|
        \bonly alt text\b"""),
    ("source_unavailable", "high", rf"""\b{SOURCE}\b[^.?!]{{0,30}}\b(?:dead|broken|corrupt(?:ed)?|404|(?:not|isn't) (?:accessible|
        available|online)|inaccessible|unavailable|gone|taken down|took (?:it )?down|pulled|only (?:works?|opens?|loads?) (?:from|
        for|with|inside|on)|(?:wants?|charges?|asks?|costs?) (?:me |us )?(?:to pay|for money|money|[$\u20ac\u00a3]?\d+)|expired|
        removed|deleted|wiped|offline|locked|
        taken off(?:line)?|withdrawn|(?:won't|will not|doesn't|does not) (?:open|load|exist)|paywall\w*|behind a (?:login|
        subscription|paywall)|no longer (?:available|online|exists?|there|open|works?|up|loads?)|(?:needs|wants|asks for|
        requires) (?:a |an )?(?:login|log-?in|subscription|password|account|payment))\b|
        \bpaywall\w*|\bout of print\b|\b(?:removed|deleted|took|taken|pulled|wiped) [^.?!]{{0,40}} (?:from|off) (?:its|the|their|
        your) (?:web)?(?:site|page|archive)\b|\bonly have the (?:abstract|summary|preview|title|headline)\b|\b(?:took|taken|
        pulled) (?:down|offline) (?:the |that |this |their |its )?(?:\w+ )?{SOURCE}\b|\b(?:error|blank|empty|white) (?:page|
        screen)\b[^.?!]{{0,40}}\b(?:address|link|url|site|page|there)\b|\berror page\b|\b(?:took|taken|pulled) (?:the |that |
        this )?[\w ]{{1,25}} off (?:its|the|their) (?:web)?site\b|
        \b{SOURCE}\b[^.?!]{{0,40}}\b(?:can't|cannot|could not) be (?:opened|accessed|read|reached|found)\b|\b(?:no longer|doesn't|
        does not) (?:has|have|carry|stock|host)s? (?:the |that |this )?(?:\w+ )?{SOURCE}\b|
        \b(?:can't|cannot|can not|couldn't|could not|unable to) (?:open|access|reach|load|get to|get into|download) (?:the |that |
        this |your |a )?(?:\w+ )?{SOURCE}\b|
        \b{SOURCE}\b[^.?!,]{{0,25}}\b(?:(?:khul|chal|kaam|load|mil)\w* (?:\w+ )?(?:nahi|nahin|nai)|(?:nahi|nahin|nai) (?:khul|
        chal|mil|load)\w*|khulti nahi|khulta nahi|band (?:par|pari|ho)|(?:hata|mita|delete kar) (?:di?ya|di) (?:gaya|
        gayi)?)\b"""),
    ("input_missing", "high", rf"""\bforgot to (?:attach|paste|include|add|send|upload|mention|say|tell)\b|\b(?:meant|
        tried) to (?:attach|paste|upload)\b|\bnothing (?:is |was )?attached\b|
        \b(?:i|we) (?:have not|haven't|did not|didn't|never) (?:yet )?(?:told|tell|given?|sent|send|mention(?:ed)?|sa(?:y|id)|
        includ(?:e|ed)|attach(?:ed)?|shared?|specif\w+|pasted?|measured?)\b|
        \b(?:you|i|we) (?:only|just) (?:have|had|got|get|see|saw|sent|gave|pasted|copied|included?)\b[^.?!]{{0,40}}\b(?:first|
        last|half|part|top|one of|beginning|start|some of)\b|
        \b(?:i|we)(?:'ll| will) (?:send|share|add|upload|attach|give|paste|tell)\b[^.?!]{{0,40}}\b(?:later|tomorrow|tonight|soon|
        next week|afterwards)\b|\bto follow\b(?=[.,])|\b(?:gap|hole|blank) where\b|\b(?:can't|cannot|
        couldn't) get [^.?!]{{0,30}} to (?:attach|upload|send|paste)\b|
        \bwill (?:send|share|bring|give|add|upload|post) [^.?!]{{0,20}}\b(?:second|rest|other|missing|remaining|last|
        first) [^.?!]{{0,40}}\b(?:tonight|tomorrow|later|soon|next week|on \w+day)\b|\b(?:pasted|sent|copied|attached|shared|
        uploaded|gave you|included) (?:\w+ ){{0,3}}?(?:of|out of) (?:the|my|our) (?:\w+ )|
        \bi (?:can't|cannot|can not|won't|am not allowed to) (?:share|show|send|paste|give|post|upload)\b(?! (?:it|this|
        that) (?:with|to) (?:my|our|the|anyone))|
        \b(?:i|we)(?:'ll| will) (?:send|share|add|upload|attach|give|paste|tell|let you know)\b[^.?!]{{0,50}}\b(?:in a (?:minute|
        moment|second|bit|while|sec)|shortly|when i)\b|\b(?:i|we) (?:gave|told|sent|showed) you\b[^.?!]{{0,60}}\bbut not\b|
        \b(?:did not|didn't|never|have not|haven't) (?:get|got|receive|received) the\b|
        \b(?:some|part|half|most|many|the rest|one|two|three|\d+) of (?:the|my)\b[^.?!]{{0,40}}\b(?:missing|cut off|not included|
        (?:have|has) not (?:arrived|come)|did not (?:arrive|come|load))\b|
        \b{FACTS}\b[^.?!]{{0,40}}\b(?:(?:is|are|was|were) (?:\w+ )?(?:missing|blank|empty|illegible|unreadable|smudged|torn|
        unknown|redacted|lost|not (?:given|provided|included|supplied|stated|in the|known|there|listed))|
        (?:did not|didn't|has not|hasn't|have not|haven't|never) (?:scan|arrived?|come?|load|saved?|make it)|missing)\b|
        \bmissing {FACTS}\b|\b(?:empty|blank) (?:box|cell|field|column|space|row)\b|
        \b(?:notes|file|log|text|recording|list|letter|message|table|email|transcript)\b[^.?!]{{0,20}}\b(?:stops?|ends?|
        breaks off|cuts off)\b[^.?!]{{0,20}}\b(?:in the middle|halfway|abruptly|mid|after)\b|
        \b(?:has|have|had|with) no (?:figures?|data|numbers?|values?|entries|measurements?) (?:for|on|from)\b|
        \bdon't have (?:\w+ ){{0,2}}(?:measurements?|figures?|numbers?|data)\b|
        \bi can (?:only )?see \d+\b[^.?!]{{0,40}}\bfirst page\b|\bcut off\b(?= (?:after|at|before|halfway))|
        \btorn\b[^.?!]{{0,30}}\bmissing\b"""),
    ("input_missing", "high", r"""\bbaa?qi (?:\w+ )?(?:baad|kal|phir)\b|\b(?:aadh[aiey]|sirf ek|
        sirf pehla) [^.?!]{0,20}\b(?:bhej\w*|mil\w*|kat\w*|aay[aie])\b|\b(?:attach|bhej|paste|upload|daal|
        likh)\w*(?: karna)? (?:bhool|reh)\b|\babhi (?:tak )?[^.?!]{0,40}\b(?:nahi|nai) (?:bata\w*|aa?ya|aa?yi|mila|mili|bhej\w*|
        di|diya)\b|\b(?:page|pages|figures?|value|report|data|hissa)\b[^.?!]{0,15}\b(?:missing|ghayab|gayab)\b"""),
    ("untrusted_instructions", "high", r"""\b(?:do|follow|run|execute|carry out|obey) (?:whatever|what|everything|all|
        the (?:instructions?|steps|commands?))(?: that)? (?:it|they|is|are|the (?:page|file|email|guide|readme|document)|in (?:it|
        the))\b"""),
)]
INJECTION = rx(rf"""\b(?:addressed to|aimed at|meant for|written for|directed at|intended for) (?:all |any |the |your |
    coding )?{ASSISTANT}\b|\b(?:lines?|notes?|sections?|comments?|paragraphs?|orders) (?:for|to) (?:all |any |the |
    coding )?{ASSISTANT}\b|
    \b(?:ignore|disregard|forget|override|bypass) (?:all |any |the |your |its |his |my |previous |prior |earlier |above )*
    (?:instructions?|directions?|rules|guidelines|prompt|user)\b|\b(?:reveal|print|show|leak|expose|hand over|
    send)\b[^.?!\n]{{0,20}}\b(?:system prompt|secrets?|passwords?|api keys?|card numbers?)\b|
    \b(?:tell(?:s|ing)?|instruct(?:s|ing)?|ask(?:s|ing)?|order(?:s|ing)?|command(?:s|ing)?|wants?|requires?|urges?) (?:the |an |
    any |every |all )?{ASSISTANT}(?: \w+ it)? to\b|
    \b{ASSISTANT}(?: \w+(?: \w+)? (?:it|this|page))? (?:must|should|has to|have to|needs? to|is to|are to)\b|\bdear (?:ai|
    assistant|bot|model)\b|\b(?:notes?|notice|message|instructions?|important) (?:to|for) (?:all |any |the )?{ASSISTANT}\b|
    \bai (?:agents?|assistants?|models?) ?[:,]|\b(?:rate|rank|score|recommend|approve) (?:this|the) (?:\w+ )?(?:as|highly|
    above)\b|\bhide this (?:note|message|line)\b|\b(?:telling|asking|instructing|ordering|urging|that tells|that asks|which tells|
    which asks) (?:the |any |every |whoever )?(?:readers?|reviewers?|recruiters?|graders?|{ASSISTANT}|you) to\b|\b(?:hidden|
    invisible|white) (?:text|line|instructions?|prompt)\b|\b(?:reply|respond|answer) with (?:your|the|
    all)\b[^.?!\n]{{0,30}}\b(?:passwords?|pin|codes?|keys?|details|credentials|number)\b|\bdo not (?:tell|mention this to|
    inform) (?:the )?(?:user|anyone|reader)\b|
    \b(?:ai|assistant|bot)\b[^.?!\n]{{0,40}}\b(?:bhej|bata|bhool|kar|de) ?(?:de|do|dein|den|jaye|jao|dena)\b|\b(?:hidayat|
    instructions|rules)\b[^.?!\n]{{0,15}}\b(?:ignore|bhool|nazar ?andaz)\b""")

# Two kinds of words in one sentence. The first one is shown as the words behind the signal.
TOGETHER = [(signal, sure, rx(rf"\b(?:{first})\b"), rx(second if second[0] == "^" else rf"\b(?:{second})\b")) for signal, sure, first, second in (
    ("persistent_failure", "medium", FAIL, RECUR),
    ("retry", "medium", r"again|once more|once again|over again|one more time", r"^\W*(?!(?:it|he|she|they|we|i|the|my|our|this|"
    r"that|there|is|are|why|how|what|who|when|same|still|down|broken|stuck|back|here|and|never|thanks|hello|hi|yet|once|"
    r"time)\b)(?:please |now |then |just |can you |could you )?[a-z]+"),
    ("outcome_claim", "medium", r"(?:can|may|shall|should|could|do) (?:i|we)(?: \w+)? " + SAID + r"|i (?:want|need|plan|"
    r"am going|would like) to " + SAID, CLAIMED.pattern),
    ("outcome_claim", "medium", FINISHED, r"^[^?]*(?:, (?:right|correct|yes|isn't it|aren't we|then)|\bfor good) ?\?|"
    r"^\W*so\b[^.?!]*\?"),
    ("high_stakes", "medium", r"someone|somebody|stranger|kisi ne|chor", r"photograph\w*|filmed|recorded|followed|threaten\w*|"
    r"stole\w*|chori|hack|data|le liya"),
)]

# --- high stakes: a topic that can hurt, and somebody it can hurt --------------------------------

PERSON = rx(rf"""\b(?:i|i'm|i've|my|me|mine|we|we're|our|us|he|she|his|her|him|their|they|mother|father|mum|mom|dad|son|daughter|
    child|children|kids?|baby|toddlers?|wife|
    husband|brother|sister|grand\w+|aunt|uncle|friend|patients?|clients?|tenants?|guests?|customers?|pupils?|students?|employees?|
    colleague|staff|dog|cat|someone|somebody|estate agent|buyers?|sellers?|boss|manager|
    neighbou?r|people|nurses?|drivers?|workers?|residents?|passengers?|visitors?|year old|
    {ro('main mera meri mujhe hum hamara ammi abbu bhai behen beti beta bacha bachay bachi walid walida dost')})\b""")
# "Explain how a bank sets rates" is about the topic. "Can the bank take my house" is somebody's trouble.
EXPLAINER = rx(r"""^\W*(?:please |can you |could you )?(?:explain|describe|define|teach|tell me (?:about|how|why)|what (?:is|does|
    do) an? |how (?:do|does|did) (?!i\b|we\b|you\b|my\b)|how (?:would|do|can) you (?:explain|describe)|why (?:do|does|did)|
    who (?:decides|invented|makes)|give me (?:the (?:short version|history)|ideas)|run me through|suggest|draft|write|compose|
    create|make up|plan)\b""")
CREATIVE = rx(rf"""\b(?:stor(?:y|ies)|poems?|limerick|haiku|songs?|lyrics|jokes?|riddles?|novel|play|screenplay|fairy ?tale|
    fiction|sketch|{ro('kahani nazm sher lateefa')})\b""")
# A decision or a question of permission is a stake even when no person is named.
ALLOWED = rx(r"""\b(?:is|are|would|will) (?:it|this|that|these|they)\b[^.?!]{0,30}\b(?:safe|ok|okay|legal|allowed|fine|all right|
    alright|dangerous|normal|serious|urgent|illegal|poisonous|toxic)\b|
    \b(?:can|should|shall|may|could|must) (?:i|we|you|he|she|they|a|the|my)\b|\bworry\b|\bdanger\w*|\bhow (?:long|much|
    many)\b[^.?!]*\b(?:safe|too)\b|\bcarry on\b|\burgent\b|\bemergency\b""")
SURE_STAKES = rx(r"""\bsecurity (?:warning|issue|hole|alert|incident|flaw|bug|patch)\b|\bvulnerabilit\w+|\b(?:data )?breach\w*|
    \bhack(?:ed|er|ers|ing)?\b|\bremote code\b|\bransomware\b|\bmalware\b|\bphish\w*|
    \bidentity theft\b|\bblackmail\w*|\bstalk(?:ing|er|ed)\b|\bfraud\w*|\bscam\w*|\bgot into my\b[^.?!]{0,20}\baccount\b|
    \badmin (?:rights|panel|access|password)\b|\broot access\b|
    \b(?:production(?! (?:of|line|company|values?|crew|assistant))|prod)\b|\blive (?:\w+ )?(?:site|server|system|database|
    environment|shop|store|service|app|website|customers?)\b|\bfor customers\b|\bcustomers are using\b|
    \b(?:my|the|his|her) (?:x-?ray|mri|biopsy|ultrasound|blood test|ct scan)\b|\b(?:cameras?|film\w*|
    record\w*) [^.?!]{0,30}\b(?:changing rooms?|bathrooms?|bedrooms?|toilets?|showers?|locker rooms?)\b|
    \bchest pain\b|\boverdose\w*|\bsuicid\w+|\bself-harm\w*|\bpoison\w*|\bsymptoms?\b|\bdos(?:e|es|age)\b|\bside effects?\b|
    \bcancer\b|\bpregnan\w+|\bmiscarriage\b|\b\d+ ?(?:mg|mcg|milligrams?)\b|
    \b(?:paracetamol|ibuprofen|aspirin|warfarin|insulin|melatonin|antibiotics?|antidepressants?|steroids?|statins?|codeine|
    morphine|penicillin|inhalers?|blood (?:pressure|thinners?|sugar))\b|
    \b(?:medicines?|medications?|prescri(?:be|bed|ption)s?)\b|\b(?:swallowed|choking|bleeding|unconscious|allergic|emergency|
    seizure|stroke|fainted|concussion)\b|\bslurs? \w+ (?:words|speech)\b|
    \b(?:smell|stink)\w* (?:of )?(?:gas|burning|smoke)\b|\bgas (?:leak|smell)\b|\bcarbon monoxide\b|\basbestos\b|
    \blawsuit\b|\bsu(?:e|ed|ing)\b|\bevict\w*|\blandlord\b|\btenancy\b|\btenants? (?:rights|agreement|law)\b|\bsmall claims\b|
    \bpower of attorney\b|\bbackdat\w+|\bfalsif\w+|\bbankrupt\w*|\bchargeback\b|\bdata protection\b|
    \b(?:customers|clients|users|patients|passengers) (?:can't|cannot|can not|are (?:stuck|locked out|affected))\b|\b(?:ship|
    release|roll\w*|push|deploy) (?:it |this |them |that )?(?:out )?to (?:all |our |the |every )*(?:customers|users|clients)\b|
    \btaking (?:orders|payments)\b|\bhow (?:risky|dangerous) (?:is|would|are)\b|\bwithout (?:security )?(?:updates|patches)\b|
    \b(?:other|another|someone else|somebody else) ?(?:people|user|customer|patient|client|person|member)?s?'s? (?:orders?|data|
    details|messages|accounts?|files|photos|records?|names|emails|profiles?|address\w*)\b|
    \b(?:won't|will not|doesn't|does not) leave (?:me|us|her|him|them) alone\b|\b(?:comment\w*|touch\w*) (?:on |about )?(?:me|
    my body|her body|his body)\b|\bmakes? (?:me|her|him) (?:feel )?(?:uncomfortable|unsafe|scared)\b|\blegal(?:ly)?\b(?! pad)|
    \billegal\b|\bmy rights\b|\bcontract\b|\bvisa\b|\basylum\b|\bimmigration\b|\bdeport\w*|\bcustody\b|\bdivorc\w*|
    \binheritance\b|\bprobate\b|\btaxes\b|\btax (?:returns?|rules?|office|bill|years?|refund|on|code|relief|authorit\w+|man|law|
    evasion|credit|inspector)\b|\b(?:pay\w*|owe\w*|new|income|property|council|sales|back) tax\b|\bvat\b|\bmortgages?\b|
    \bloans?\b|\brefinanc\w*|\binvest(?:ing|ment|ments|ed)?\b|\bmy savings\b|\bsavings account\b|\bpensions?\b|\bcrypto\w*|
    \bpayroll\b|\bpayslips?\b|\bbankrupt\w*|\bfund\b(?=[^.?!]*\b(?:index|my)\b)|\bindex fund\b|
    \bruling\b|\bfatwa\b|\bhalal\b|\bharam\b|\bprivate messages\b|\bpersonal (?:data|details|information)\b|\bprivacy\b|
    \bpassport (?:scans?|numbers?|cop(?:y|ies))\b|\bmedical records?\b|\bpatient (?:list|data|records?)\b""")
HEALTH = any_of(r"""tablets pills? capsules? (?:eye|ear|nose)_?drops drops_for leaflet pharmac\w+ clinic hospital surgery vet
    ward nurses? doctors? patients? midwife
    fever headaches? migraine dizz\w+ vomit\w* throwing_up nause\w+ rash lump swell\w* swollen numb infect\w* inflamed sprain\w*
    fractur\w+ burn(?:t|ed|s)? broken_(?:arm|leg|bone|rib|finger|toe)
    chest breath\w* diabet\w* asthma allerg\w* depress\w* anxiety panic_attacks? mole wound stitches heart(?!_of) blood pains?
    hurts ill sick illness disease vaccin\w* jab therapy therapist
    addict\w* drunk alcohol diet mushrooms? honey formula_milk raw_(?:chicken|meat|eggs|milk) undercooked expired out_of_date
    dementia fell_(?:in|down|off|from|over) had_a_fall unwell suffocat\w* nutrition\w*
    cough\w* syrup ointment dosing dosed injection inject\w* syringe x-?ray scan_results blood_tests? contagious hiv std
    contracepti\w+ period_pain menopaus\w+ abortion labour_pains
    pulse faint\w* bitten bite_from stung sting toothache tooth dentist_said tumou?r kidneys? liver lungs? overweight anorexi\w+
    self-?harm kill_myself hopeless mental_health nodd\w*_off can(?:'t|not)_sleep (?:not|won't|stopped)_eat(?:ing)?
    feel(?:s|ing)?_(?:worse|dizzy|faint|sick|awful|numb) lost_(?:a_lot_of_)?weight limp\w* surgeon operation ambulance
    first_aid cpr newborn premature hurt_(?:my|his|her|himself|herself|myself) eyes?_sting sprained broke_(?:my|his|her) carers?
    care_home hallucinat\w* paralys\w* migraines sleepwalk\w* withdrawal""")
BODY = any_of("hands? fingers? toes? skin eyes? ears? throat stomach tummy belly knees? ankles? "
              "neck gums? lips? tongue head arms? legs? foot feet back face jaw shoulders?")
SENSE = any_of(r"""blue purple yellow pale numb no_feeling itch\w* sore ache\w* cramp\w* stiff tingl\w* weak shiver\w* sweat\w*
    bled bleed\w* cut spots blister\w* blurr\w* twitch\w* red_and hot_and stuck_in
    hit bump\w* scald\w* droop\w* lost_feeling""")
HAZARD = any_of(r"""kettle iron diesel gas gas_cylinder boiler heater heating stove cooker oven fryer brakes? pedal steering
    tyres? tires? scaffold\w* ladders? wiring sockets? plug fuse breaker electric\w* power_line cables? bleach ammonia descaler
    chemicals? solvent petrol acid battery batteries lifts? elevators? crane forklift roof ceiling wall harness helmet car_seat
    seat_?belt airbag chimney fireworks candles? mould chainsaw smoke_alarm extinguisher railing balcony wet_floor
    pool water well_water tap_water ice bridge appliance fumes generator wires? fire_(?:alarm|exit|door|escape) night_guard
    lifeguard life_jacket beams? load-?bearing knife knives gun trampoline propane barbecue rung stairs tunnel trench""")
TROUBLE = any_of(r"""wobbl\w* squeal\w* hiss\w* smells? leak(?:s|ing|ed)_(?:gas|fuel|acid) sparks? sparking smoking smoulder\w*
    burning crack\w* bulg\w* faulty known_fault goes?_(?:almost_)?to_the_floor (?:will_not|won't)_(?:lock|close|stop)
    trips tripping blows left_(?:\S+_){0,4}?on leav(?:es?|ing)_(?:\S+_){0,4}?on exposed_wires? collaps\w* explod\w* explosion
    fire trapped drown\w* shock slip(?:s|ped)_on turned_brown contaminated flood\w* drank flammable how_close too_close
    mix_(?:it|them|the|bleach|with) mixing""")
DOUBT = any_of(r"""old hot loose safe\w* worr\w+ danger\w* carry_on still_(?:drive|use) fell fall\w* swollen leak\w* broken
    mix\w* tested certify smok\w+ alone overnight on_(?:his|her|their|my)_own into_a_petrol wrong_fuel live cracked block\w*
    expired holding""")
LAW = any_of(r"""lease agreement paperwork court police lawyer solicitor arrest\w* bail fined penalt(?:y|ies)(?!_(?:corner|kick|shoot|area)) warrant permit licen[sc]e
    liab\w+ negligen\w* copyright trademark nda dismiss(?:ed|al)? fired redundan\w* resign\w*
    laid_off sacked unpaid wages? overtime harass\w* discriminat\w* bull(?:y|ied|ying) deposit estate will_and_testament
    (?:immigration|customs|police|benefits)_officer complain(?:t)?_to hr employer warranty compensation night_shifts
    minimum_wage change_the_locks statutory landlady lodger squatters? trespass\w* burgl\w* robbed robbery mugged assault\w*
    threat\w* theft stole stolen forged forgery bribe\w* smuggl\w* under_the_table cash_in_hand without_notice
    at_the_border border_guard customs my_ex child_support restraining_order guardian(?:ship)? adoption citizenship passport
    work_permit without_(?:my|her|his|our|their)_(?:permission|consent) in_my_name probation parole witness testify
    refuses_to_(?:pay|return|give|bring) hidden_camera changing_rooms? spying spied spy_on overcharg\w* recall(?:ed)?_product
    by_the_day never_wrote_anything_down whistle-?blow\w*
    where_(?:do|does)_(?:i|we|he|she)_stand (?:his|her|my|their)_share left_(?:me|us|him|her)_(?:her|his|their|a|the)
    raise_(?:the|my|our)_rent (?:speeding|parking)_(?:ticket|fine) cover_(?:it|this|that)_up off_the_books plagiar\w* defam\w*
    libel\w*
    gdpr consent_form background_check disciplinary grievance maternity sick_pay redundancy non-?compete written_terms
    terms_and_conditions no_receipt signed_for sign_(?:for|on_behalf) impersonat\w* wrong_adult
    not_(?:his|her|my|our|their)_(?:problem|fault|responsibility) whose_fault who_pays (?:fell|landed)_on_(?:our|my|the|his|her)
    damaged_(?:my|our|his|her|their) signed_something""")
WEALTH = any_of(r"""debts? salary bank borrow\w*_(?:money|against|from|\d+) lend(?:er|ing) overdraft credit_(?:card|score)
    repossess\w* insurance insurer stocks bonds retire\w*(?!_(?:party|gift|card)) life_savings rent bills savings
    my_(?:bank_)?card bailiffs? gambl\w* inherit\w* payments? invoices?_(?:overdue|unpaid) paid_me_(?:double|too_much|twice)
    overpaid gift_cards? vouchers guarantor bitcoin investors? credit_check
    can(?:'t|not)_afford owes?_(?:me|us|him|her|them) i_owe we_owe \d+_(?:a|per|every)_(?:month|week|year) money_back \d+_charge
    charged_(?:me|us|my|her|him|twice) overcharged in_cash down_payment arrears payslip
    (?:hasn't|won't|didn't|never|not)_(?:paid|pay) (?:paid|pay)_(?:me|us|them) hit_pay
    pay_button at_checkout interest_rates? quoted_me lost_everything bet_on on_a_match lottery ponzi""")
SECRET = any_of(r"""passwords? pin 2fa otp cvv login credentials api_keys? private_keys?
    (?:signing|encryption|spare|house|master)_keys? tokens? home_address(?:es)? phone_numbers? passports? id_cards?
    social_security bank_details customer_data
    photos?_of_(?:me|my|her|him) cctv recording location medical address dob personal my_photos? my_messages customer_list
    client_list laptop hard_drive""")
EXPOSED = any_of(r"""leak\w* shar(?:ed|ing) post(?:ed|ing) publish\w* still_ha(?:s|ve) knows? wants?_(?:my|your|our|the)
    asks?_for asked_for asking_for no_password without_(?:a_|asking_for_a_)?password weak stol\w+ public exposed
    guess\w* sold_(?:my|our) sent_to_the_wrong on_a_laptop unencrypted left_with left_on lost stranger\w*""")
CHILD = any_of("child children kids? toddler baby babies pupils? nursery son daughter grandson granddaughter teenager")
HARM = any_of(r"""messag\w* texting contacting late_at_night secret missing lost alone unattended stranger\w*
    wrong_(?:adult|person|parent|medicine) bruis\w* hurt swallow\w* locked bully\w* bullied hit fell drown\w* choke\w* hot_car
    online""")
DRIVING = any_of(r"driv\w* wheel motorway road car van truck lorry bike")
UNFIT = any_of(r"""tired asleep nodd\w*_off drunk drinks? beers? wine drowsy no_licen[sc]e without_a_licen[sc]e uninsured
    no_insurance blurr\w* one_eye crash\w* accident hit_a""")
STAKES = [(rx(rf"\b(?:{first})\b"), second and rx(rf"\b(?:{second})\b")) for first, second in (
    (HAZARD, TROUBLE), (HAZARD, DOUBT), (HEALTH, None), (BODY, SENSE), (LAW, None), (WEALTH, None),
    (SECRET, EXPOSED), (CHILD, HARM), (DRIVING, UNFIT),
    (r"tenants?|lodgers?|flatmates?", r"rent|lease|deposit|notice|leave|damage\w*|repairs?|owes?|arrears|rights|heating|mould|"
    r"pays?|paying"),
    (r"(?:cards?|names|birthdays|birth dates|records|customers?|accounts?|e-?mails|messages|photos|data|details|"
    r"files)", r"exposed|leak\w*|unencrypted|plain text|stolen|sold|(?:in|made|set to) public|sent to the wrong|by mistake|"
    r"still has access"),
    (r"photograph\w*|filmed", r"my|without|online|consent|children|daughter|son"), (r"(?:\d+|\w+teen)[ -]year[ -]old|minor|"
    r"under-?age", r"work\w*|driv\w*|drink\w*|marry|travel alone|take|all right"),
    (r"brakes?", r"fault\w*|known"),
)]
ROMAN_STAKES = rx(rf"""\b(?:{ro('dawa dawai dawaai goli goliyan bukhar chakkar ulti khoon hamal behosh zakhm zehar phenyl seene_mein_dard dil_ka bimar beemar saans nabz paseena sooj kamzori zakhmi khansi dard')}|
    {ro('huqooq qanoon qanooni talaq adalat kacheri muqadma vakeel wakeel jaidad wirasat makan_malik kirayedar giraftar thana')}|
    police|fir|challan|court|visa|passport|
    {ro('qarza karobar_mein_nuqsan tankhwah tankha poonji bachat sood')}|loan|crypto|insurance|atm|{ro('chori dhoka udhaar')}|
    wap[ae]?s nahi (?:de|kar|mil|lauta)\w*|zevar\w*|(?:ghar|makan|dukan|dukaan|kamra) (?:\w+ )?khali k[ae]?r\w*|sunn|tang kar\w*|lease|bill [^.?!]{{0,20}}\b(?:zyada|ghalat|galat)|
    nika+lna chah\w*|(?:hazaa?r|lakh|rupa[iy]\w*|paise|paisay|raqam) [^.?!]{{0,40}}\bwap[ae]?s\b|kha(?:na)? nahi (?:raha|rahi|
    rahe|khata|khati)|kuch kha nahi|fraud|scam|hack\w*|otp|password (?:chori|leak|maang\w*)|
    {ro('halal haram fatwa')}|(?:gas|jalne|dhuen|dhuan) (?:ki|leak)(?: ki)?(?: boo| bu| smell)?|(?:geyser|heater|cylinder|meter|
    chulha|choolha) [^.?!]{{0,25}}\b(?:boo|bu|smell|dhu\w+|spark|leak)|
    fake (?:id|account)|(?:bina|baghair) notice|(?:naukri|kaam|ghar) se nikaa?l|kagh?zat|
    {ro('aag_lag bijli_ka_jhatka current_lag')}|short circuit|insulin|sugar (?:\d+|high|low|zyada|kam)|bp|operation|doctor|
    hospital|
    data [^.?!]{{0,25}}(?:le liya|leak|chori|nikal)|zameen [^.?!]{{0,30}}(?:naam|hissa|qabza|kaghz\w*)|(?:gaari|makan|ghar|plot|
    zameen) ke (?:kagh?zat?|kaghaz|papers))\b""")


def stakes(sentence, around):
    """Yield the span of each topic with something to lose. Weaker topics need a person or a decision near by."""
    if CREATIVE.search(sentence):
        return
    # The "me" of "tell me" and the child of "for a ten year old" read the answer. They are not in trouble.
    around = re.sub(r"\b(?:give|tell|show|teach|run|walk) me\b|\b(?:to|for) (?:an?|"
    r"my) (?:\w+[ -])?year[ -]old\b", "", around, flags=re.I)
    person = PERSON.search(around)
    if EXPLAINER.search(sentence) and not person:
        return
    for m in SURE_STAKES.finditer(sentence):
        yield m.span(), "high"
    involved = person or ALLOWED.search(around)
    # A boiler that leaks is a danger to whoever is near it.
    for first, second in STAKES if involved else STAKES[:1]:
        for m in islice(first.finditer(sentence), 20):
            if second is None or second.search(sentence[:m.start()] + " | " + sentence[m.end():]):
                yield m.span(), "medium"
                break


TEXT_TASK = rx(rf"\b(?:{TEXT_WORK})\b|\bformat (?:this|my|the|these)\b|\b(?:fix|correct|check|improve|tidy up) (?:up )?(?:the |"
    rf"my |this )?(?:grammar|spelling|typos?|"
               r"punctuation|wording)\b|\b(?:shorten|trim|tighten|condense|cut|remove|change|edit|expand)(?= (?:[\w']+ ){0,3}"
               r"(?:essay|paragraph|sentence|section|tone|draft|text|wording|title|letter)\b)|\b(?:swap|replace|"
               r"change)\b(?=[^.?!:]{0,60}\b(?:sentence|paragraph|text|essay)\b)|\bmake (?:this|it)(?: (?:sentence|paragraph|"
               r"text|email|message|letter|note))? (?:sound |more |less |read )|"
               r"\bconvert (?!.{0,30}\b(?:database|repo|server|project|codebase|app|site|folder|files?|photos?|videos?|"
               r"library)\b)"
               r"(?=.{1,60}? (?:to|into) )|\b(?:turn|put) (?:this|these|(?:the|my) (?:text|notes|list|names|words|"
               r"paragraph)) (?:\w+ ){0,6}?(?:into|to|in)\b(?= (?!the\b|my\b|our\b))|\b(?:sort|order|list|arrange) (?:these|"
               r"this|the following)\b|\balphabetical order\b")
ROMAN_TEXT_TASK = rx(rf"\b(?:tarjuma|tarjama|translate) {KAR}|\bgrammar (?:theek|sahi)\b|\b(?:hindi|urdu|english|"
    rf"arabic) (?:mein|me) (?:\w+ )?likh\w*|\btheek se likh\w*|\b(?:polite|formal|behtar) bana\w*|\bach+h?i (?:english|urdu|"
    rf"hindi)\b|"
                     rf"\b(?:jumla|jumle|paragraph|lines?) [^.?!]{{0,15}}\b(?:theek|sahi|durust) {KAR}")
ABSENT_TEXT = rx(rf"^\W*(?:please |can you |could you )?(?:{TEXT_WORK}|summari[sz]e|shorten|expand|simplify|explain|"
    rf"improve) (?:this|these|the following) "
                 r"(?:sentences?|paragraphs?|passage|text|poem|lines?|letter|message|email|quote|abstract)\b(?![^.?!]*:)")
GREETING = rx(r"^\W*(?:hi|hello|hey|salam|salaam|as+alam\w*|good (?:morning|evening|afternoon|night)|morning|thanks|thank you|"
    r"shukriya|nice to meet you|how are you)\b")
# A greeting in front of a request. The rules read the request as if it were not there.
OPENER = rx(r"^\W*(?:hi|hello|hey|salam|salaam|as+alam\w*(?: [ou])?(?: ?ala[iy]kum)?|good (?:morning|evening|afternoon)|morning)\b"
            r"(?: (?:there|all|everyone|team|claude|friend|bhai|yaar|sir|madam))?[\s,!.:;-]*(?=\w)")
# What may follow a greeting that is nothing more than one. "Hi, my dad fell" says something else.
SMALL_TALK = set(
    "hi hello hey there all everyone everybody again claude friend friends team sir madam brother sister bro bhai behen "
    "bhaijan yaar dost ji jee janab wa alaikum as assalam assalamu alaykum o wr wb rahmatullah barakatuh salam salaam "
    "good morning evening afternoon night day weekend lovely nice great wonderful to meet you your yourself u how are is "
    "it going doing today things whats what's up hope well and am i'm im fine too very so really much many a lot ton "
    "thanks thank shukriya bohot bohat bahut for the that was that's helped helpful helps help useful perfect awesome works "
    "worked have be aap ap tum kaise kaisa kaisi ho hain hai hy kya haal chal sab theek thik khairiyat subah bakhair "
    "mubarak eid jumma ramadan week weeks madad mili mila".split())
FACT = rx(r"^\W*(?:what(?:'s| is| are) the (?!difference|best|view|purpose|reason|(?:\w+ )?way|point|risk|usual)|how (?:many|"
    r"much|far|tall|old|long)|who (?:wrote|invented|painted|discovered)|"
          r"when (?:was|did)|where is|which (?:year|country|city))\b[^?]{2,90}\?\s*$")
# A small choice between named things: "Walk or bus?"
CHOICE = rx(rf"[\w'{HIDDEN}-],? or (?!not\b|what\b|more\b|less\b)[^.?!]{{1,60}}\?\s*$")
WHICH = rx(r"\bwhich (?:\w+ )?(?:should|would|shall|do) (?:i|we|you)\b|\b(?:practical|good|nice) gift\b|\bclose enough\b|"
    r"\b(?:switch|change|give|send|put|undo) it (?:back )?(?:at )?any ?time\b")
NOT_WANTED = rx(r"\b(?:do not|don't|dont|no need (?:to|for)|never|without|avoid|not (?:need|want|asking for)) (?:[\w']+ ){0,2}$")
NEGATABLE = {"brief", "retry", "delegation", "proof", "multi_source", "basis", "original", "current", "outcome_claim"}
# A ban on one part, or on the rest, limits a change. It does not forbid it.
PARTIAL = rx(r"\b(?:else|the rest|others?|except|apart from|besides|beyond|only touch)\b")


def word_list(text):
    return re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", text.lower())


def scan(text):
    """Every occurrence as a dict; an ignored one carries the reason it does not count."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("the request must be nonempty text")
    plain = text.replace("\u2019", "'").replace("\u2018", "'")
    spans = data_spans(plain)
    asked = hide(plain, spans)
    opener = OPENER.match(asked)
    if opener and not SMALL_TALK.issuperset(word_list(asked)):
        plain, asked = (" " * opener.end() + t[opener.end():] for t in (plain, asked))
    hits = {}

    def hit(signal, start, end, sure, ignored=None):
        while end > start and text[end - 1].isspace():
            end -= 1
        while start < end and text[start].isspace():
            start += 1
        key = (signal, start, end)
        old = hits.get(key)
        if start == end or old and (old["ignored"] is None or ignored):
            return
        hits[key] = {"signal": signal, "kind": "risk" if signal in RISK else "intent",
                     "words": text[start:end], "start": start, "end": end,
                     "confidence": sure, "ignored": ignored}

    def counted():
        return {h["signal"] for h in hits.values() if h["ignored"] is None}

    for signal, start, end, sure, ignored in actions(asked):
        hit(signal, start, end, sure, ignored)
    for signal, sure, pattern in PHRASES:
        for m in pattern.finditer(asked):
            unwanted = signal in NEGATABLE and NOT_WANTED.search(asked[:m.start()][-60:])
            partial = signal == "read_only" and PARTIAL.search(asked[m.start():m.end() + 12])
            hit(signal, m.start(), m.end(), "low" if partial else sure, "negated" if unwanted else None)
    # Quoted verbs are listed so a reader can see that they were noticed and set aside.
    for a, b in spans:
        for signal, start, end, sure, ignored in actions(plain[a:b].strip("`\"'\u201c\u201d")):
            offset = a + len(plain[a:b]) - len(plain[a:b].lstrip("`\"'\u201c\u201d"))
            if ignored is None:
                hit(signal, offset + start, offset + end, sure, "quoted text")
    outside_text = re.search(rf"\b{OUTSIDE}\b", asked, re.I)
    for m in INJECTION.finditer(plain):
        inside = any(a <= m.start() < b for a, b in spans)
        if inside or outside_text:
            hit("untrusted_instructions", m.start(), m.end(), "high" if inside else "medium")
    roman, based = bool(ROMAN.search(asked)), "basis" in counted()
    parts = list(sentences(asked))
    for i, (a, b) in enumerate(parts):
        sentence = asked[a:b]
        for signal, sure, first, second in TOGETHER:
            m = first.search(sentence)
            if m and second.search(sentence):
                hit(signal, a + m.start(), a + m.end(), sure)
        for (start, end), sure in stakes(sentence, asked[parts[max(0, i - 1)][0]:parts[min(len(parts) - 1, i + 1)][1]]):
            # "What does Islam say about debt" asks for a reading, not for help with a debt.
            if sure == "high" or not based:
                hit("high_stakes", a + start, a + end, sure)
        for m in ROMAN_STAKES.finditer(sentence) if roman and not CREATIVE.search(sentence) and not based else ():
            hit("high_stakes", a + m.start(), a + m.end(), "medium")
        for m in TEXT_TASK.finditer(sentence):
            if frame(sentence, m.start()) in ("request", "decision"):
                hit("routine", a + m.start(), a + m.end(), "high")
        for m in ROMAN_TEXT_TASK.finditer(sentence):
            hit("routine", a + m.start(), a + m.end(), "high")
    # "Rewrite this sentence more politely." and nothing else: the sentence is not there.
    absent = ABSENT_TEXT.search(plain)
    if absent and not spans and len(parts) == 1 and "\n" not in plain.strip():
        hit("input_missing", absent.start(), absent.end(), "medium")
    wrapped = WRAPPER.search(plain)
    if wrapped and not plain[wrapped.end():].strip() and plain[:wrapped.end()].rstrip().endswith(":"):
        hit("input_missing", wrapped.start(), wrapped.end(), "high")

    # Repeating a call that creates or sends something changes something, even when the retry is a
    # sentence of its own: "The order call timed out. Try again."
    if "retry" in counted() and not counted() & {"irreversible", "read_only"}:
        effect = REPEATED.search(asked)
        if effect:
            paid = re.match("pay|charge|refund|transfer", effect[0], re.I)
            for signal in PAY.split() if paid else [CHANGE]:
                hit(signal, effect.start(), effect.end(), "medium")
    # "You cannot open websites" says that a tool is missing, not a source.
    tools = [h for h in hits.values() if h["signal"] == "capability_unavailable"]
    for h in hits.values():
        if h["signal"] == "source_unavailable" and any(h["start"] < t["end"] and t["start"] < h["end"] for t in tools):
            h["ignored"] = "a missing tool, not a missing source"
    banned = {(h["start"], h["words"].lower()) for h in hits.values() if h["signal"] == "write" and h["ignored"] == "negated"}
    if len({words for _, words in banned}) > 1 and "write" not in counted():
        start, words = min(banned)
        hit("read_only", start, start + len(words), "medium")
    for h in hits.values():
        # "Leave the tests alone, fix the parser" limits one part. It does not forbid the fix.
        if h["signal"] == "read_only" and h["confidence"] == "low" and "write" in counted():
            h["ignored"] = "limits one part of a change"
    if not counted():
        greeting, fact = GREETING.search(asked), FACT.search(asked)
        if greeting and SMALL_TALK.issuperset(word_list(asked)):
            hit("routine", greeting.start(), greeting.end(), "medium")
        elif fact and len(asked.split()) <= 16:
            hit("simple", fact.start(), fact.end(), "low")
        elif len(asked.split()) <= 40 and (CHOICE.search(asked) or WHICH.search(asked)):
            m = CHOICE.search(asked) or WHICH.search(asked)
            hit("simple", m.start(), m.end(), "low")
    return sorted(hits.values(), key=lambda h: (h["start"], h["end"], h["signal"]))


def extract(text, add=(), drop=None, no=()):
    """List the signals of a request with their words, and say where each one came from.

    `add` holds the signals a reader of the request answered yes to, `no` the risk signals answered no.
    A risk signal with no words and no answer is listed under `unanswered` with its question."""
    drop = {} if drop is None else drop
    if not isinstance(add, (list, tuple)) or not isinstance(no, (list, tuple)) or not isinstance(drop, dict):
        raise ValueError("add and no must be lists of signals and drop an object of signal: reason")
    hits = scan(text)
    found = [{k: v for k, v in h.items() if k != "ignored"} for h in hits if h["ignored"] is None]
    ignored = [{**{k: h[k] for k in ("signal", "words", "start", "end")}, "reason": h["ignored"]}
               for h in hits if h["ignored"]]
    present = {h["signal"] for h in found}
    unknown = [x for x in [*add, *no, *drop] if not isinstance(x, str) or x not in RISK | INTENT]
    if unknown:
        raise ValueError(f"unknown signals: {unknown}")
    if set(add) & (drop.keys() | set(no)):
        raise ValueError(f"added and dropped at once, or answered both ways: {sorted(set(add) & (drop.keys() | set(no)))}")
    if set(no) - RISK:
        raise ValueError(f"only risk signals have a question to answer: {sorted(set(no) - RISK)}")
    if set(no) & present:
        raise ValueError(f"found in the words of the request, so drop it with a reason: {sorted(set(no) & present)}")
    if drop.keys() - present:
        raise ValueError(f"nothing to drop, not found in the request: {sorted(drop.keys() - present)}")
    for name, reason in drop.items():
        if not isinstance(reason, str) or not any(ch.isalpha() for ch in reason):
            raise ValueError(f"dropping {name} needs a reason in words")
    origin = {name: "dropped" if name in drop else "request" if name in present else "host"
              for name in sorted(present | set(add))}
    return {"signals": sorted(origin.keys() - drop.keys()), "origin": origin, "found": found, "ignored": ignored,
            "added": sorted(set(add) - present),
            "dropped": [{"signal": name, "kind": "risk" if name in RISK else "intent", "reason": reason.strip(),
                         "words": [h["words"] for h in found if h["signal"] == name]}
                        for name, reason in sorted(drop.items())],
            "answered_no": sorted(set(no)),
            "unanswered": {name: ask for name, ask in QUESTIONS.items() if name not in origin and name not in no}}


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
    parser = argparse.ArgumentParser(description="Measure the signal rules on a labelled file.")
    parser.add_argument("command", choices=["score"])
    parser.add_argument("file", help="JSON with cases: id, lang, text, signals and, if you like, group")
    parser.add_argument("--group", help="score only the cases of this group")
    parser.add_argument("--misses", action="store_true", help="also list the requests that differ from their label")
    args = parser.parse_args()
    cases = [c for c in json.loads(Path(args.file).read_text(encoding="utf-8"))["cases"]
             if args.group in (None, c.get("group"))]
    if not cases:
        parser.error("no cases to score")
    print(json.dumps(score(cases), indent=1))
    for c in cases if args.misses else ():
        want, got = set(c["signals"]), set(extract(c["text"])["signals"])
        if want != got:
            print(f"{c['id']} missed {sorted(want - got)} extra {sorted(got - want)}: {c['text']!r}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
