---
name: hellow-ig-create
description: Create Hellow Export Instagram content. Covers skills 5 repurpose, 6 reel, 7 carousel, 8 caption, 9 story and 10 human. The daily image post always uses caption and human; the others are on demand. Use when writing a caption or building any Instagram, Facebook or LinkedIn post for Hellow Export.
---

# Hellow Export Instagram: repurpose, reel, carousel, caption, story, human

Same brand and the same hard rules as hellow-ig-plan: only facts from catalog.json, never invent claims, a failed step never blocks the daily post. Image specs: JPEG, at most 8 MB, aspect ratio between 4:5 and 1.91:1. Public image URL pattern: https://raw.githubusercontent.com/hellowexport/hello-export-posts/main/posts/<file>.jpg (push the file to the repo first).

## 5. repurpose (on demand)
Turn a source (a product page, a reference poster, a catalog entry, a website page the owner names) into a post. Take facts only, rebuild the visual. The owner's photo rule: photos and posters the owner sends are REFERENCE only, so cut the product out, replace the background, remove extra items and third-party brand names, and render a branded poster with `scripts/make_post.py`. If a site cannot be reached from the shell, ask the owner for the original photo instead of working around the block. Only the owner's own material or material used with permission.

## 6. reel (on demand, never in the daily image task)
`scripts/make_reel.py` builds a 1080x1920 reel. Instagram needs a public MP4 (`create_video_post`); licensed Instagram music cannot be added through the API. The owner asked for changes to the sample Royal Reel and has not said what, so always ask before posting any reel.

## 7. carousel (on demand)
2 to 10 images in the same aspect ratio. Push the JPEGs to `posts/`, then: Instagram Windsor `create_carousel_post` (`items` with `image_url` and `alt_text`), LinkedIn Windsor `create_multi_image_post`, Facebook Metricool `createScheduledPost` with all URLs in `media` (about 5 minutes ahead, blogId 8614036). Record the ids in catalog.json under `extra_posts`.

## 8. caption (used every daily run)
- Hinglish in Roman script, friendly and professional, like the shop owner talking.
- Line 1 is the hook, at most 125 characters, because that is all that shows before "more". Use the angle from the `viral` skill when there is one.
- 5 to 9 short lines in total, check-mark bullets for features, a few emojis (3 to 5).
- One ask only: call or DM. Finish with "Order / enquiry: +91 90332 62666, DM karein ya call karein" and "Roz naye products ke liye follow karein @hellow_export".
- MOQ: write "MOQ: <value>" only if the product has a `moq`; otherwise "MOQ aur rate ke liye call karein".
- 5 to 10 relevant hashtags, always including #HellowExport.
- Alt text for the image: one plain factual sentence, at most 1000 characters.
- Limits: Instagram caption 2200, LinkedIn 3000. For Facebook and LinkedIn replace "@hellow_export" with "Hellow Export"; on LinkedIn keep at most 3 hashtags.
- Use ONLY the facts listed for the product in catalog.json.

## 9. story (on demand)
Instagram `create_story` takes an image (JPEG) or a video, 9:16 recommended, no caption. Build a 1080x1920 canvas in brand navy with the poster centred, push to `posts/`, then post. Stories vanish after 24 hours.

## 10. human (used every daily run, after caption)
Edit pass so the caption reads like a person wrote it. Remove em dashes, and AI-sounding words and phrases (elevate, unlock, seamless, game-changer, in today's fast-paced world, delve, "not just X but Y" patterns). Break up forced lists of three. Use short natural Hinglish sentences and contractions. Keep emojis to a few. Never change a fact while editing.
