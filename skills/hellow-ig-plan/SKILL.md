---
name: hellow-ig-plan
description: Plan Hellow Export's Instagram (@hellow_export) content. Covers skills 1 plan (daily rotation pick), 2 viral (competitor angle gap), 3 audit (insights review, on demand) and 4 profile (bio and profile review, on demand). Use at the start of every daily product post, and when the owner asks for an account audit or profile review.
---

# Hellow Export Instagram: plan, viral, audit, profile

Brand: Hellow Export, @hellow_export (Windsor.ai connector `instagram`, account 17841472735873977), Surat, Gujarat. Importer of e-commerce products plus plastic injection moulding manufacturer. Audience: customers and wholesale buyers. Contact +91 90332 62666. Data lives in `catalog.json` of repo hellowexport/hello-export-posts.

Hard rules for all four skills: use only facts that are in catalog.json or that you fetched in this run. Never invent numbers, prices, MOQ, certificates or claims. A failed or empty skill step must never block the daily post: note it for the status report and carry on.

## 1. plan (used every daily run)
1. Read catalog.json. Collect everything posted in the last 30 days: every `products[].posted` entry and every `extra_posts` entry with a date inside the window.
2. Optional cross-check: pull the last 30 days of posts from Instagram with Windsor `get_data` (call `get_fields` first). If it errors, skip it.
3. Rotate on two axes: product category (`category` field in catalog.json) and post type (product poster, factory/manufacturing carousel, bulk offer).
4. Pick today's product: the first product in catalog order with `ready=true` and an empty `posted` list whose `category` differs from the category of the most recent post. If every ready product has the same category as the last post, take the first ready product. Never repost, never use `ready=false`.
5. Write one line for the status report: the product chosen and why (for example "last post was bathroom, so kitchen next").

## 2. viral (used every daily run, best effort)
1. Run 2 or 3 WebSearch queries about the chosen product's category aimed at Indian and wholesale content, for example "<product> wholesale supplier India", "<product> reels India". Look at how competitors, marketplaces and distributors present it: hooks, claims, formats, what they leave out.
2. Find ONE angle gap that Hellow can truthfully fill (for example: nobody shows bulk supply or "MOQ aur rate ke liye call karein", or competitors only show retail photos). The angle must use only catalog facts.
3. Hand the angle to the `caption` skill as the hook idea. Never copy competitor text, images or claims.
4. If search fails or nothing is usable, say "no usable result" in the status and use the default angle: main feature plus bulk enquiry.

## 3. audit (on demand only, not part of the daily post)
When the owner asks for an account review, fetch Instagram insights with Windsor (`get_fields` first): followers, reach, impressions, likes, comments, saves, shares, per post. Report in Hinglish: best and weakest posts, best posting time seen in the data, what to repeat, what to drop. Quote only numbers you actually fetched and say which date range they cover.

## 4. profile (on demand only, not part of the daily post)
Review the account name, bio, contact button and link, highlights, and the look of the grid. Suggest improvements as a short list. You cannot edit the bio with the available tools, so give ready-to-paste text. The bio must use only brand facts (Import + Plastic Injection Moulding, wholesale and bulk supply, Surat Gujarat, phone number).
