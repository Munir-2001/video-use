# Claude Code in two minutes, even if you have never opened a terminal (keyword TERMINAL)

You need: a Claude Pro or Max subscription (claude.ai), and the app called Terminal
(Mac) or PowerShell (Windows). Both are already on your computer.

## Mac
1. Press ⌘ + Space, type `Terminal`, press Enter. A plain text window opens. That is it.
2. Paste this one line and press Enter:
   ```
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   Wait for "installed". Close the window and open Terminal again.
3. Type `cd ` (with a space), then drag your invoices folder from Finder into the window,
   press Enter. The window is now "inside" that folder.
4. Type `claude` and press Enter. The first time it opens a browser page to log in with
   your Claude account. Come back to the window.
5. Paste the first-job prompt (the other file) and press Enter. Say yes when it asks.

## Windows
1. Press the Windows key, type `PowerShell`, press Enter.
2. Paste this one line and press Enter:
   ```
   irm https://claude.ai/install.ps1 | iex
   ```
   Close PowerShell and open it again.
3. Type `cd ` then paste the folder path (right-click the folder, "Copy as path"), Enter.
4. Type `claude`, Enter, log in once in the browser.
5. Paste the first-job prompt and press Enter. Say yes when it asks.

## If something is off
- "command not found" after install: close the window and open a new one.
- It asks for permission before changing files. Read what it says, then type `y`.
- Nothing happens for a minute: it is reading the files. Forty PDFs take about a minute.

Checked on: <date to fill when you time it on a clean account>. Plan needed: <confirm Pro or Max, dated>.
