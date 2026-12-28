---
name: reel-post
description: Write the posting pack for a finished promo reel — title, caption, and hashtags per platform plus a posting checklist with AI-voice disclosure and link placement. Use when the user is about to post a reel/Short and needs the caption, title, hashtags, or a pre-post checklist.
---

# Reel post pack

The video is half the deliverable. The title, caption, and first
comment decide whether the right people find it and can act on it.
One pack per platform, matching that platform's single CTA.

## Per-platform pack

### Instagram (CTA: FOLLOW)
1. Caption: hook line first (the reel's promise), 2-3 short lines of
   what it does, "Link in bio" for the URL, then FOLLOW line.
2. Hashtags: 5-10 specific ones (product category + audience), not
   30 generic tags. Put them at the end or in the first comment.

### Facebook (CTA: FOLLOW)
1. Caption can carry the full URL (links are clickable); put the link
   after the hook line, not buried at the bottom.
2. 3-5 hashtags maximum; Facebook discovery leans on shares and
   groups more than tags.

### YouTube Shorts (CTA: SUBSCRIBE)
1. Title: benefit + product, under ~50 characters, `#Shorts` at the
   end. The title is searchable — use the words buyers type.
2. Description: one line + URL + SUBSCRIBE line; pin a comment with
   the link.

### LinkedIn (CTA: Connect)
1. Caption: professional framing — problem, what you built, who it
   helps, URL, Connect line. First two lines must stand alone before
   the "see more" fold.
2. 3-5 industry hashtags; no hashtag walls.

Templates with fill-in examples: `templates/caption-templates.md`.

## Posting checklist

1. Correct file for this platform (CTA in video matches platform).
2. Cover/thumbnail set (see `reel-thumbnail`).
3. Caption proofread; product name and URL correct; link tested.
4. Disclosure: if the voice is TTS/AI-generated or the platform asks
   about AI content, use the platform's AI-content label. Synthesized
   music bed needs no licence credit, but never claim it is a
   commercial track.
5. Accessibility: captions burned in (renderer does this); add the
   platform's caption track too where available.
6. Post, then verify on the live post: video plays, cover shows,
   link works, CTA visible. Report the live URL to the user.
7. Reply to early comments; pin the link comment where supported.

## Guardrails

- No engagement bait, no fake giveaways, no view/income promises in
  caption or title.
- Hashtags must describe the actual product/audience; no hijacking
  unrelated trending tags.
- One CTA per post, matching the video outro. Do not add "and
  subscribe on YouTube" to an Instagram caption.
- Posting to the user's accounts only with their explicit go-ahead
  for that post.

## Output format

```
Platform: instagram
Title (YouTube only): ...
Caption:
<ready to paste>
Hashtags: ...
First/pinned comment: ...
Checklist: file/cover/link/disclosure verified: ...
```
