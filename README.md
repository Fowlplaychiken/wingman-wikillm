# WikiLLM for Wingman

Ask your Wingman about the game while you play. It answers from an offline library, links to the original article in chat, and remembers your field notes between sessions.

![An explorer’s field notebook beside a spacecraft window](docs/field-guide.webp)

## Install

1. Quit Wingman. On the release page, open **Assets** and download the ZIP that starts with `wiki_llm-`. [Latest release](https://github.com/Fowlplaychiken/wingman-wikillm/releases/latest)
2. Press **Win+R**, paste `%APPDATA%\ShipBit\WingmanAI\custom_skills`, and press **Enter**. If `custom_skills` is missing, create it in the `WingmanAI` folder.
3. Extract the ZIP, then copy the **wiki_llm** folder into `custom_skills`. The file `main.py` should be directly inside `custom_skills\wiki_llm`.
4. Open Wingman and enable **WikiLLM** in your assistant’s skills. Ask **“Why’s it so hard to see on Aberdeen?”** The starter guides are ready immediately.

**Lookups work offline.** WikiLLM reads saved articles and notes on your PC. Adding an online source and checking for updates use the internet separately. You can turn off **Check online wikis for updates** and keep searching your library.

Try **“How do I start Auto GPS?”** followed by **“How do I turn it off?”** Wingman can pass the subject from your conversation. If it is unclear, WikiLLM asks which feature you mean. The lookup keeps no conversation history.

**Want a picture?** Say “Show me a diagram of quantum travel” or “Draw a chart of mining”. When a reviewed guide matches, WikiLLM requests a separate local window with steps you can follow. You can also say “Show me a diagram of that” immediately after a matching guide lookup. Close the window when finished. A guide describes the procedure. Check the game for your current readings.

## What’s on board?

| Source | Available with a fresh install |
| --- | --- |
| [Field guides](wiki_llm/guides/README.md) | Eight offline guides covering flight, engineering, careers, Star Citizen 5.0 and cockpit setup. |
| [Star Citizen Wiki](docs/sources.md#community-archive) | 3,626 articles from September 2023. The first local import works offline. Newer titles and excerpts refresh separately. |
| [RSI Galactapedia](docs/sources.md#galactapedia-feed-observation-2026-11-22) | The optional community feed needs internet for the first download. Saved articles are available offline. |

Your notes, history and added sources stay in your own library. New players get the same starter articles and an empty notebook.

Ask **“How much of the Galactapedia do we have on board?”** for actual coverage on your computer. A count of titles includes pages the library has yet to save.

Ask **“Will my PTU credits transfer to LIVE?”** or **“How do I enable Game Telemetry on 5.0 LIVE?”** WikiLLM keeps test and live builds separate. For patch-specific answers, name one build at a time.

Try **“What’s the difference between RADR and MISL?”** The [cockpit guide](wiki_llm/guides/alpha-5.md#what-does-inbound-missile-mean-on-the-hud) distinguishes a warning from a launch control and explains how to read decoy and noise counts. WikiLLM can explain an instrument without seeing your current readings.

## Cockpit help

Ask **“How do I play Flight Mix?”**, **“Can I save the previous song?”** or **“Does Auto GPS type /showlocation for me?”** The answers are included offline.

Try **“How do I open the Wingman cockpit on my tablet?”**, **“Will Wingman find my existing telemetry passphrase?”** or **“Why did Wilma pause during the cockpit simulator?”** The [cockpit guide](wiki_llm/guides/cockpit-companions.md) also covers radio controls, warning displays and phone setup.

**“When were the field guides reviewed?”** checks the copy you installed. Guides update with skill releases. Enabled publishers refresh separately while Wingman runs. A recent catalog check can still leave individual articles missing.

## Add a wiki or game API

Paste the wiki’s home address or the API’s public collection address in Wingman chat and say **“Add this to my library.”** WikiLLM checks the address and starts saving pages in the background. Say **“Check this address first”** to see what it found before adding it. If WikiLLM needs more information, it asks for the missing address or API fields.

Say **“List my sources,” “Pause the Wesnoth wiki,” “Resume the Wesnoth wiki,”** or **“Remove the Wesnoth wiki.”** Pausing stops updates and hides its articles. Removing it also takes it off your list. Add it again to use its saved pages. To use only your own sources, switch off **Use the Star Citizen library**.

Say **“How much of this wiki can I read offline?”** Coverage depends on the pages and download permissions the publisher provides. [API examples, offline exports and coverage checks](docs/sources.md)

## Your field notes

| Say this | What happens |
| --- | --- |
| “Remember I parked the Ursa at the east gate. I call it the rover.” | Once confirmed, the note is searchable by either name. |
| “Correction. I parked at the north gate.” | Wingman keeps the history and uses the latest confirmed location. |
| “Where did we leave the rover?” | It can recall that location next session. If two notes share the nickname, it asks which one. |
| “Link that to my cargo note.” | Wingman can find the related topic later without reading the whole notebook into chat. |

**Automatically draft game notes** lets Wingman propose notes from your observations. Turn it off to save only on request. Ask **“Which notes need review?”** to check drafts. [How names, linked notes and Markdown work](docs/sources.md#field-notes)

Your library stays on your PC. A hosted Wingman model can receive the notes it uses to answer you.

To upgrade, quit Wingman and replace the old **wiki_llm** folder with the new one from the ZIP. Your library and notes live in `%USERPROFILE%\.starcitizen-wiki`. Copy that folder to back them up. [Community article license and attribution](docs/sources.md#community-archive)
