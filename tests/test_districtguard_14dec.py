"""owner 14 Dec: a story the paper filed under our district but whose own place (location line) is another district is held"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "poster"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research_free"))
import districtguard
import allnews
import post


def test_filed_under_us_but_place_is_other_district(monkeypatch):
    A = districtguard._allnews()
    monkeypatch.setattr(A, "url_district", lambda u: "coimbatore")
    row = {"source": "https://www.dinamani.com/tamilnadu/2026/Dec/14/x", "headline_ta": "மீமிசல் கடற்கரை வழியாக இலங்கைக்கு ஹெராயின் கடத்தல்: 5 பேர் கைது",
           "location": "மீமிசல் கடற்கரை, புதுக்கோட்டை மாவட்டம்", "caption": "x"}
    assert "another district" in districtguard.wrong_district(row, ("coimbatore",))


def _own_word(A):
    for n, v in vars(A).items():
        if n.endswith("_WORDS") and isinstance(v, list):
            for w in v[:6]:
                if isinstance(w, str) and districtguard.own_place(w, A):
                    return w
    return ""


def test_own_place_in_location_or_head_is_kept(monkeypatch):
    A = districtguard._allnews()
    w = _own_word(A)
    assert w
    monkeypatch.setattr(A, "url_district", lambda u: "coimbatore")
    row = {"source": "https://www.dinamani.com/tamilnadu/2026/Dec/14/x", "headline_ta": f"{w} மத்திய சிறையில் கைதிகள் மோதல்", "location": w, "caption": "x"}
    assert districtguard.wrong_district(row, ("coimbatore",)) == ""



def test_city_road_in_headline_does_not_override_other_district_event_location(monkeypatch):
    A = districtguard._allnews()
    monkeypatch.setattr(A, "url_district", lambda u: "coimbatore")
    row = {
        "source": "https://www.dinamani.com/tamilnadu/2026/Dec/14/x",
        "headline_ta": "திருக்காம்புலியூர்: கோவை-ஈரோடு சாலையில் ரவுண்டானா கோரிக்கை",
        "location": "திருக்காம்புலியூர், முனியப்பன் கோவில் அருகே, கரூர்",
        "caption": "திருக்காம்புலியூர் பகுதியில் கோரிக்கை",
        "slides_spec": '{"loc":"திருக்காம்புலியூர், கரூர்"}',
    }
    assert "another district" in districtguard.wrong_district(row, ("coimbatore",))


def test_coimbatore_location_is_not_rejected_for_neighbouring_road_name(monkeypatch):
    A = districtguard._allnews()
    monkeypatch.setattr(A, "url_district", lambda u: "coimbatore")
    row = {
        "source": "https://www.dinamani.com/tamilnadu/2026/Dec/14/x",
        "headline_ta": "கோவை-ஈரோடு சாலையில் சிங்காநல்லூர் பகுதியில் போக்குவரத்து மாற்றம்",
        "location": "சிங்காநல்லூர், கோயம்புத்தூர்",
        "caption": "சிங்காநல்லூர் பகுதியில் போக்குவரத்து மாற்றம்",
    }
    assert districtguard.wrong_district(row, ("coimbatore",)) == ""


def test_district_guard_failure_is_held(monkeypatch):
    def broken():
        raise RuntimeError("place database unavailable")
    monkeypatch.setattr(districtguard, "_allnews", broken)
    row = {"source": "https://example.com/story", "headline_ta": "கோவை செய்தி", "location": "கோவை"}
    assert districtguard.wrong_district(row, ("coimbatore",)).startswith("held: district validation")


def test_picked_story_guard_failure_is_held(monkeypatch):
    def broken(_):
        raise RuntimeError("place database unavailable")
    monkeypatch.setattr(allnews, "other_district", broken)
    row = {"headline_ta": "கோவை செய்தி"}
    assert post.picked_wrong_district(row).startswith("held: district validation")


def test_english_other_district_location_is_held(monkeypatch):
    A = districtguard._allnews()
    monkeypatch.setattr(A, "url_district", lambda u: "coimbatore")
    row = {
        "source": "https://www.dinamani.com/tamilnadu/2026/Dec/14/x",
        "headline_ta": "கோவை-ஈரோடு சாலையில் ரவுண்டானா கோரிக்கை",
        "location": "Karur, Tamil Nadu",
        "slides_spec": '{"loc":"Karur, Tamil Nadu"}',
        "caption": "Public request",
    }
    assert "another district" in districtguard.wrong_district(row, ("coimbatore",))

 
def test_explicit_caption_location_overrides_coimbatore_road_headline(monkeypatch):
    A = districtguard._allnews()
    monkeypatch.setattr(A, "url_district", lambda u: "coimbatore")
    row = {
        "source": "https://www.dinamani.com/tamilnadu/2026/Dec/14/x",
        "headline_ta": "கோவை-ஈரோடு சாலையில் ரவுண்டானா கோரிக்கை",
        "location": "Chennai",
        "caption": "🚧 செய்தி விவரம்\\n📍 இடம்: திருக்காம்புலியூர், கரூர் மாவட்டம்",
        "slides_spec": "{}",
    }
    assert "another district" in districtguard.wrong_district(row, ("coimbatore",))
