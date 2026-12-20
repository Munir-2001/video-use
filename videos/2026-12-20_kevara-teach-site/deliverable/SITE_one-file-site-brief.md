# The one-file site brief

How my Kevara site is laid out so I can change any line myself in seconds, and the first prompt to build one like it with Claude Code.

## The idea

Most of the words on the site sit in plain files, outside the design. To change a line, I open the file, rewrite it, save, and the page updates. No agency, no two-week wait.

My own home page uses **two** files: `content.js` for the words, `story.js` for the scroll scenes (that file came later, when the page grew into a scroll story). A few headlines still sit inside the design itself. **Start yours with one file**, and split it only if it grows.

## The rule at the top

Both files open with the same rule. Mine reads, word for word:

> Everything the home page says, in one place. Claims here must be backed by brand/proof.md: no invented clients, numbers, reviews or awards. Blocks that need proof the brand doesn't have yet (testimonials, client logos) are left out rather than faked.

**Nothing I can't prove.** Keep a short list of what you can show (projects, qualifications, real results with permission). Every claim on the site comes from that list. No testimonials yet? Leave the section out. Examples are labelled as examples.

## The sections, and what to write in each

| Section | What to write |
|---|---|
| **Opening** | One short headline about the result you give, plus a few example cards of a normal week's work, labelled "Examples". |
| **The problem** | Three to six short lines the client recognises from their own week. One sentence each. |
| **The turn** | One line that answers the problem: what changes when they work with you. |
| **How it works** | Your three steps, a few words each, and what keeps the client in control. |
| **Facts** | Only numbers you can prove. Fewer real ones beat many vague ones. |
| **What you do** | Your three or four areas, one plain sentence each. |
| **Work** | Real projects: name, one-line summary, picture. |
| **About you** | Your photo, name, role, and one sentence in your own words. |
| **Questions** | The five questions clients really ask you, answered plainly. |
| **Contact** | One line asking for the one thing you want them to do. |

## How to use it with Claude Code

1. **Open an empty folder in Claude Code** and paste the prompt below.
2. **Fill in the content file** with your own words, section by section. Run `npm run dev`, open `localhost:3000`, and watch each change appear as you save.
3. **Put it online for free:** ask Claude Code to *"put this project in a private GitHub repository"*. Then sign in at vercel.com with GitHub, choose **Add New → Project**, pick the repository and press **Deploy**. Every change you push goes live on its own; add your own domain under **Settings → Domains**. (Vercel's free plan is meant for personal, non-commercial sites; read its terms before you put a business on it.)

## The first prompt

```
Build me a one-page website with Next.js (App Router, plain JavaScript).

Rules:
- Every word the page shows lives in one file, lib/content.js, as plain
  named lists and objects. No copy written inside the components.
- The first lines of lib/content.js are this comment: "Everything the page
  says, in one place. No invented clients, numbers, reviews or awards.
  Sections that need proof I don't have yet are left out, not faked."
- Sections, in this order: opening, problem, turn, how it works, facts,
  what I do, work, about me, questions, contact. Fill content.js with
  short placeholder text marked [REPLACE] so I can see what goes where.
- Scroll animations: the opening stays pinned while a few example cards
  land one per scroll; everything else fades up as it scrolls into view.
  Use GSAP with ScrollTrigger and Lenis for smooth scrolling. Respect
  "reduce motion": no animation for people who turn it off.
- Works on a phone first. No database, no login, no environment variables.

When it runs, tell me which file to edit and how to start it.
```

Which line on your site would you change first?

---
From Munir Abbasi · AI coach
