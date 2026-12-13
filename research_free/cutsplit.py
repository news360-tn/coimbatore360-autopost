"""owner 13 Dec 21:43 (Coimbatore RN-1181: ONE Dinamalar notice with TWO cut days - 14 Dec and 15 Dec, each with its own substations and
areas - went out as one reel): a POWER-CUT notice that lists several cut dates is written as ONE STORY PER CUT DAY. Each story carries only
that day's substations and areas and its own time window; each is its own Sheet row (own story id), with the same source link.

  cut_dates(text, ...)   the coming cut days the notice names (today .. today + 7) - two or more = split
  instruction(day, ...)  the writer's extra instruction for one day's story (only that day's substations / areas, every one of them,
                         substation by substation in the voice, the best-known area first, the district-first headline)
  when_word(day, today)  இன்று / நாளை / நாளை மறுநாள் / '' (a later day: the date alone)

Different cut days of one notice are never duplicates of each other (collect.is_dup): a split story is a duplicate only of a filed story
of the SAME source and the SAME cut day. CUT_SPLIT_FORCE=1 (a one-time run by the owner) skips the duplicate checks for split stories.
The same file on all 7 pages."""
import datetime
import os
import re

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
MONTHS = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]
SHORT = {"ஜன": 1, "பிப்": 2, "மார்": 3, "ஏப்": 4, "ஜூன்": 6, "ஜூலை": 7, "ஆக": 8, "செப்": 9, "அக்": 10, "நவ": 11, "டிச": 12}
CUT = re.compile(r"மின்\s*தடை|மின்தடை|மின்\s*நிறுத்த|மின்\s*வெட்டு|power\s*(?:cut|shut|outage)", re.I)
_MON = "|".join(sorted(MONTHS + list(SHORT), key=len, reverse=True))
MON_DAY = re.compile(r"(" + _MON + r")\.?\s*(\d{1,2})(?!\d)")
DAY_MON = re.compile(r"(?<!\d)(\d{1,2})\s*(?:-?ஆம்|ம்)?\s*(?:தேதி\s*)?(" + _MON + r")")
NUM = re.compile(r"(?<![\d.])(\d{1,2})[./-](\d{1,2})[./-](20\d\d|\d\d)(?![\d.])")
DAY_ONLY = re.compile(r"(?<![\d.])(\d{1,2})\s*(?:-?ஆம்|ம்|ந்)\s*(?:தேதி|நாள்)")
FORCE = "CUT_SPLIT_FORCE"


def _mon(word):
    if word in MONTHS:
        return MONTHS.index(word) + 1
    return SHORT.get(word.rstrip("."))


def _near(day, today, ahead=7):
    return today <= day <= today + datetime.timedelta(days=ahead)


def cut_dates(text, title="", today=None):
    """the coming cut days the notice names (sorted). [] or one day = no split."""
    today = today or datetime.datetime.now(IST).date()
    t = f"{title or ''}\n{text or ''}"
    if not CUT.search(t):
        return []
    days = set()

    def add(y, m, d):
        try:
            x = datetime.date(y, m, d)
        except (ValueError, TypeError):
            return
        if _near(x, today):
            days.add(x)
    for m in MON_DAY.finditer(t):
        mo = _mon(m.group(1))
        if mo:
            add(today.year + (1 if mo < today.month - 6 else 0), mo, int(m.group(2)))
    for m in DAY_MON.finditer(t):
        mo = _mon(m.group(2))
        if mo:
            add(today.year + (1 if mo < today.month - 6 else 0), mo, int(m.group(1)))
    for d_, m_, y_ in NUM.findall(t):
        add(int(y_) + (2000 if len(y_) == 2 else 0), int(m_), int(d_))
    for m in DAY_ONLY.finditer(t):      # '14ம் தேதி' with no month: the next such day
        d = int(m.group(1))
        for k in range(0, 8):
            x = today + datetime.timedelta(days=k)
            if x.day == d:
                days.add(x)
                break
    return sorted(days)


def when_word(day, today=None):
    today = today or datetime.datetime.now(IST).date()
    k = (day - today).days
    return {0: "இன்று", 1: "நாளை", 2: "நாளை மறுநாள்"}.get(k, "")


def dated(day, today=None):
    """'நாளை (டிசம்பர் 14)' / 'நாளை மறுநாள் (டிசம்பர் 15)' / 'டிசம்பர் 17'"""
    w = when_word(day, today)
    d = f"{MONTHS[day.month - 1]} {day.day}"
    return f"{w} ({d})" if w else d


def instruction(day, all_days, district="", today=None):
    """the writer's instruction for the story of ONE cut day of a several-day notice"""
    others = ", ".join(f"{MONTHS[x.month - 1]} {x.day}" for x in all_days if x != day)
    head = f"{district} மாவட்டத்தில் {dated(day, today)} <N> பகுதிகளில் மின்தடை" if district else f"<district> மாவட்டத்தில் {dated(day, today)} <N> பகுதிகளில் மின்தடை"
    return (
        "OWNER INSTRUCTION FOR THIS STORY (power cut of SEVERAL days - one story per day): this article lists power cuts on "
        f"{len(all_days)} days. Write ONLY the cut of {MONTHS[day.month - 1]} {day.day}. Use ONLY the substations (துணை மின் நிலையம்), "
        f"areas and time window the article gives for {MONTHS[day.month - 1]} {day.day}; leave out everything of {others} completely "
        "(not one area, not one substation, not the other date).\n"
        f"- tamil_headline: \"{head}: <time window>\" - <N> = the real number of AREAS of this day (count the areas, never the "
        "substations). Use the date exactly as written here.\n"
        "- reel_script: start with the day, the time and the best-known area of this day, then go SUBSTATION BY SUBSTATION: "
        "\"<substation> துணை மின் நிலையம்: <every area of it>.\" Name EVERY substation of this day. Name every area when it fits the "
        "power-cut length (up to 160 words); if the list is too long, keep every substation name and as many areas as fit - the caption "
        "has the full list. End with the usual follow line.\n"
        "- caption: the headline, the day and time, then one line per substation: \"🏘️ <substation> துணை மின் நிலையம்: <every area>.\" - "
        "the COMPLETE list of this day, nothing left out.\n"
        f"- slides_spec: hl1 \"{district or '<district>'} மாவட்டத்தில் {dated(day, today).replace('டிசம்பர் ', 'டிச.')} மின்தடை\" (short), hl2 the 1-2 "
        "best-known areas of this day (never the hl1 place again).")


def forced():
    return os.environ.get(FORCE, "") == "1"


def same_day_story(row, art, fr_):
    """True when a filed row is the story of the SAME cut day as this split story (same source): the only duplicate of a split story"""
    day = art.get("cut_day")
    if not day:
        return True
    try:
        rd, _ = fr_.cut_day(str(row.get("headline_ta") or ""), row.get("published") or row.get("researched") or "")
    except Exception:
        return True
    return rd == day
