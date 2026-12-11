"""TEMP (branch only, never merged): the same news scenes with our picture template and Kovai Minnal's, same service and seed"""
import os, sys, json
sys.path.insert(0, "research_free")
import imagegen, collect
THEIRS = ("{scene} "
          "Photorealistic press photograph from Coimbatore city, Tamil Nadu, India. One single continuous frame (no collage, no panels), "
          "tall vertical 9:16 composition, the main subject in the centre, full-frame camera, sharp focus across the frame, natural light, "
          "true-to-life colours, documentary photojournalism. No text, no letters, no numbers, no signboards, no logos, no watermarks, "
          "no brand names, no company logos, no product labels, no recognisable faces. Keep the lower third visually simple (road, wall, ground, sky).")
NEW = ("{scene} "
       "Realistic on-the-spot news photograph of exactly this incident in Coimbatore, Tamil Nadu, India, taken by a press photographer "
       "minutes after it happened. Show only the people, objects and place the scene describes, in ordinary everyday local surroundings. "
       "One single continuous frame (no collage, no panels), tall vertical 9:16 composition, the main subject large and close in the centre, "
       "full-frame camera, sharp focus, natural light that matches the time of day of the news, true-to-life clear colours with bright, "
       "well-exposed detail (not dull, not grey, not over-saturated), documentary photojournalism. No text, no letters, no numbers, "
       "no signboards, no logos, no watermarks, no brand names, no product labels, no recognisable faces. Keep the lower third visually "
       "simple (road, wall, ground, sky).")
SCENES = json.load(open("tools/imgcmp/scenes.json"))
os.makedirs("tools/imgcmp/res", exist_ok=True)
for i, sc in enumerate(SCENES, 1):
    for tag, tpl in (("ours", collect.IMG_TEMPLATE), ("kovai", THEIRS), ("new", NEW)):
        try:
            data = imagegen.generate(tpl.format(scene=sc), seed=1000 + i, free_only=True)
            open(f"tools/imgcmp/res/{i}_{tag}.jpg", "wb").write(imagegen.to_story_size(data))
            print("ok", i, tag, imagegen.USED)
        except Exception as e:
            print("fail", i, tag, str(e)[:200])
