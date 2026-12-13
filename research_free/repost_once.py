"""owner 13 Dec (one time only): write the 14 Dec power cut (RN-1168) again with the new district-first rule and post it now.
Same writer chain and checks as a backend news; the Instagram duplicate hold is skipped for this one story only."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backend_news as B
import collect
import run as writer

OLD = os.environ.get("REPOST_ID", "RN-1168")
rows = (collect.bridge("recent") or {}).get("rows") or []
row = next((r for r in rows if str(r.get("story_id")) == OLD), None)
if not row:
    sys.exit(f"{OLD} not found in the Sheet's recent rows")
link = str(row.get("source") or "").strip()
B.log(f"{OLD}: source {link}")
req = {"id": f"repost-{OLD}", "kind": "news", "link": link, "by": "owner (Claude repost)",
       "note": ("POWER CUT. Start the headline AND the first voice sentence with the DISTRICT: 'கோவை மாவட்டத்தில் நாளை (டிசம்பர் 14) மின்தடை' "
                "then the time window. Never start with a small area. On the cover (hl1) use the best-known area: '<area> உட்பட பல பகுதிகளில் டிச.14', "
                "hl2 the time. List every area in the script and caption, best-known areas first.")}
story, why = B.build(req, collect, writer, [])
if not story:
    sys.exit("not written: " + str(why))
story["note"] = f"manual link; {B.FOLLOW_NOTE} of {OLD} (owner repost, district first) | " + str(story.get("note") or "")
B.log("headline:", story.get("tamil_headline"))
B.log("script:", str(story.get("reel_script") or "")[:400])
if not collect.send_batch([story], [], images=not story.get("images")):
    sys.exit("the Sheet did not take it")
B.log("saved as", B.story_id(collect, story))
collect.trigger_posting([])
