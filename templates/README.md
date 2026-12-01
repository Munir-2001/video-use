# templates/ — whole-video shapes

A **card** is a style atom (how a caption looks, how a thing moves). A **template** is the
shape of a whole reel: the beats in order with their timing, what each beat does to the
viewer, the visual grammar, the caption rule, the sound, and what to swap for our topic.
Before a reel is written, the plan names a template (`plan.template`); the writer writes
the script to its beats, the planner follows its visual recipe, the critic checks the
script against it.

Patterns only, never assets: nothing from a reference video is reused. The frames are kept
for study (`frames/`), the source video stays out of git (`templates/_work/` is scratch).

## Make one

"make a template from <url>": the reel is downloaded with yt-dlp (public, no login, no
cookies), frames are pulled with ffmpeg (a 2 fps sheet of the whole and a 4 fps sheet of
the hook), the speech is transcribed locally, and Claude writes `templates/<slug>/template.md`
from the frames and the words. Max 12 templates; retire the ones the numbers never pick.

## Links and source files
- `links.md`: every link the user sends, dated, with its status. Added before anything else.
- The source video lives at `templates/<slug>/source.mp4` after the download, git-ignored.
  It is a study copy: the motion agent may look at it to match timing, the critic may
  compare against it. It is never cut into a reel and never shared. Our version is built
  from our own assets following the template.
- `_inbox/`: manual drops for reels that cannot be downloaded publicly.

## Files
- `index.md` one line per template: slug · shape in ten words · best for which slot · source.
- `<slug>/template.md` the shape (sections: Source · Shape · Beats · Visual grammar ·
  Captions · Sound · Swap for us · Cards it uses · Engine notes).
- `<slug>/frames/*.jpg` contact sheets. `<slug>/transcript.json` the word timings.
