---
name: hellow-ig-engage
description: Handle Hellow Export Instagram engagement. Covers skills 11 comment, 12 reply and 13 dm. Never used inside the daily image-post task; use only when the owner explicitly asks to comment, answer comments or answer direct messages.
---

# Hellow Export Instagram: comment, reply, dm

The daily post task must NOT use these three skills (status "NOT USED, not allowed in this task"). Use them only when the owner asks in chat. Tools: Windsor.ai connector `instagram`, account 17841472735873977.

Rules for all three:
- Hinglish, short, friendly and polite. Sign off with the phone number only when the person wants to order: +91 90332 62666.
- Never quote a price, MOQ, delivery time, stock, discount, certificate or product claim that is not in catalog.json. For price or MOQ questions answer: "MOQ aur rate ke liye call karein +91 90332 62666".
- Never argue. For abuse or spam use `hide_comment`. Never delete a comment or a message unless the owner asks.
- Draft first and show the owner the draft and the target; send only after the owner approves, unless the owner has said to auto-reply to a specific kind of message.

## 11. comment
`create_comment` works only on the account's own posts (the API cannot comment on other accounts). Use it for a first comment such as extra hashtags or a call-to-action under a fresh post.

## 12. reply
`reply_to_comment` answers a comment on the account's own posts. Read the comments with Windsor `get_data` (`get_fields` first), answer questions with catalog facts, thank genuine praise, and leave unanswerable questions for the owner with a note.

## 13. dm
`reply_to_message` sends a text reply to a person who messaged first, and only inside 24 hours of their last message (Instagram's rule). Use the `message_from_id` of their message as `recipient_id`. Qualify the enquiry in one or two lines (product, quantity, city) and then point to the phone number.
