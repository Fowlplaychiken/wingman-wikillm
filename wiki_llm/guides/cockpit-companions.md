# Cockpit displays and voice controls

Reviewed 2026-12-28.

## How do I put the Wingman cockpit on my tablet or phone?

In Wingman AI 3.3.4 or Wingman 3.3.2, open **Cockpit → Other screens → Tablet and phone**. On the same trusted Wi-Fi, scan the code or type the displayed address into the device’s browser. Keep Wingman open. Anyone on that network with the address can change layouts. Keep the address private. [Wingman tablet setup](https://github.com/ShipBit/wingman-ai/blob/3.3.4/docs/star-citizen-cockpit.md#on-a-tablet-or-phone)

## Why is my cockpit empty?

Wingman 3.3.4 needs a live session for real gauges. In **Settings → Star Citizen**, check the Telemetry switch and any passphrase message. Spawn in the game and take the pilot seat for ship readings. To arrange tiles with the game closed, choose **Start the simulator**. Its readings are examples. [Wingman cockpit setup](https://github.com/ShipBit/wingman-ai/blob/3.3.4/docs/star-citizen-cockpit.md#try-it-without-the-game)

## Why did Wilma and Navigation pause during the Wingman cockpit simulator?

The simulator in Wingman 3.3.4 and Wingman 3.3.2 can show a practice ship with Game Telemetry off. Wailing Wilma 0.1.179 and Wailing Wilma 0.1.178 pause instrument reports when they detect practice data. Wingman Navigation 0.1.22 (also 0.1.21, 0.1.20, 0.1.18, 0.1.17, 0.1.16) pauses route guidance. Wingman 3.3.4 stops a running simulation when it sees a new game session. If you start the simulator again in-game, it takes over until you stop it or restart the game. Stop the simulator, allow eight seconds after the next check, then ask “Wilma, data check.” [Wingman simulator](https://github.com/ShipBit/wingman-ai/blob/3.3.4/docs/star-citizen-cockpit.md#try-it-without-the-game)

## Do I need VerseMFD to use a Wingman cockpit?

Wingman 3.3.4 includes its own cockpit. Its panels can change when you walk, fly or enter combat. You can also keep a fixed layout. VerseMFD is a separate display with optional tablet controls and VerseGuide directions. A ship panel alone cannot tell which camera you’re using. [Wingman cockpit](https://github.com/ShipBit/wingman-ai/blob/3.3.4/docs/star-citizen-cockpit.md) · [VerseMFD setup](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md)

## Which Wingman skill do I need to install for VerseMFD panels?

Use the [Windows setup ZIP](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/releases/latest/download/VerseMFD-Wingman-Setup.zip) for Wingman Navigation & Tablet Controls, SC Radio, Enhanced Timers and Wailing Wilma. Enable only the skills you want on the same assistant in [Wingman AI](https://www.wingman-ai.com/). In VerseMFD, Wingman Controls connects the panels. Wingman Flight can share seat and travel status. The separate Wingman Navigation add-on handles spoken VerseGuide directions. [Three add-ons](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#which-add-on-do-i-need)

## Open VerseMFD full screen on a phone or tablet without a browser address bar

Open VerseMFD on a trusted network and enable Other devices. Pair using the address and code displayed on the PC. On iPhone, use Safari, choose Share, then Add to Home Screen. Turn on Open as Web App when offered. Launch the icon and pair there if asked. Pick Compact for a landscape phone. Keep separate displays for independent pages. [Pair a display](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/layout/README.md#pair-over-wi-fi) · [Apple’s web app instructions](https://support.apple.com/guide/iphone/open-as-web-app-iphea86e5236/27/ios/27)

## Why are the VerseMFD tabs hard to tap on my iPhone?

Swipe sideways to change pages if the iPhone Home indicator covers the bottom tabs. On the PC, import the [phone layouts](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/releases/tag/displays-v0.1.5) and create a new display. Compact has four large tabs at the top. Crew Compact adds a fifth tab for Discord audio and needs [Voice Comms](https://github.com/Fowlplaychiken/VerseMFD-Discord-Voice). On the phone, rotate to landscape, press and hold an empty area, then choose Pick another MFD. Check the new display before removing the old one. Imported templates leave existing displays in place.

## How do I reopen my VerseMFD display after a restart?

Open the same Home Screen icon on the same trusted Wi-Fi. If you see a Show button with your display name, tap it. If the PC is missing, check Other devices in VerseMFD on the PC and use the address shown there. Press and hold an empty part of the display to choose Keep the screen on. A cable and screen mirroring are optional. [Wi-Fi setup](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/layout/README.md#pair-over-wi-fi)

## Can I use GameGlass and VerseMFD on one phone or tablet?

Open both displays on the same device and switch between their home screen icons. Connect the [GameGlass app for iPhone](https://apps.apple.com/us/app/gameglass/id1456188473) or [app.gameglass.gg](https://app.gameglass.gg/) to GameGlass Hub. Pair VerseMFD separately using Other devices on the PC. A GameGlass Shard and a VerseMFD layout use separate systems. [Pair a VerseMFD display](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/layout/README.md#pair-over-wi-fi)

## Use GameGlass in Safari or on the iPhone Home Screen without the App Store or an Apple account

On the phone, open [app.gameglass.gg](https://app.gameglass.gg/) in Safari. Tap Share, then Add to Home Screen. Launch the icon and sign in with your GameGlass account. Run GameGlass Hub on the gaming PC and use the same network. The web app works without an App Store download. GameGlass lists iOS 13 and Safari 13 or later. [Browser setup](https://support.gameglass.gg/en/articles/7231455-connect-to-gameglass-from-your-touchscreen-device) · [Minimum requirements](https://support.gameglass.gg/en/articles/7231929-minimum-requirements)

## Why is GameGlass stuck on Signing In on my iPhone?

Open [app.gameglass.gg](https://app.gameglass.gg/) in Safari and sign in with the same GameGlass account you use for Hub. If Safari works, keep using the web app or update GameGlass in the [App Store](https://apps.apple.com/us/app/gameglass/id1456188473). Older iPhone versions had fixes for cookies and single sign-on. If both versions stall, check [service status](https://status.gameglass.gg/) and [GameGlass sign-in help](https://support.gameglass.gg/en/articles/13267368-problems-or-errors-while-signing-in). Pairing VerseMFD again will not fix a GameGlass login.

## Why do my screens switch tabs together?

Each tablet shows one display. Press and hold the screen and choose Pick another MFD. Select Pilot on one and Operations on another to keep the same tabs with independent selection. Flight Deck switches pages automatically. Use the native [GameGlass](https://gameglass.gg/) app for your Shards. [Display choices](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/layout/README.md)

## Fix a VerseMFD panel that says “Open Wingman to connect” but Wingman is already open

Open your assistant’s skills in Wingman AI and enable **Wingman Navigation & Tablet Controls**. Turn on **Tablet controls**, save and enable SC Radio on that same assistant. In VerseMFD, allow Wingman Controls under Add-ons → Modules. Ask “Check tablet controls.” If the skill is missing, use the [setup ZIP](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/releases/latest/download/VerseMFD-Wingman-Setup.zip). Keep your existing panels. The separate VerseMFD Navigation add-on is optional for radio.

## Install the missing Wingman Navigation skill in Wingman AI

Quit Wingman from the tray. Extract the [setup ZIP](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/releases/latest/download/VerseMFD-Wingman-Setup.zip). Right-click **Install Skills.ps1** and choose **Run with PowerShell** or use the folder steps in **START HERE.html**. Reopen Wingman. Enable Wingman Navigation & Tablet Controls on one assistant. These steps apply to Wingman Navigation 0.1.22 (also 0.1.21, 0.1.20, 0.1.18). Keep one copy per skill.

## Missing, blank or offline SC Radio and Wingman tablet controls

In Wingman Controls 0.1.5, follow the setup tips on a disconnected panel. For Wingman Controls 0.1.4 or 0.1.5, review Wingman Controls in VerseMFD under Add-ons → Modules. Enable Tablet controls on one assistant in Wingman Navigation and ask “Check tablet controls.” A linked panel still needs SC Radio, Enhanced Timers or Wailing Wilma enabled on that same assistant. [Display setup](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module#add-a-display)

## Which tablet buttons select and tune a custom radio station?

On the Radio console in Wingman Controls 0.1.4 or Wingman Controls 0.1.5, or on the separate Stations panel, use Prev or Next to preview a station without interrupting playback. This includes custom stations in SC Radio’s station list. Tap Tune within 20 seconds. Back and Skip move between tracks. List starts your personal playlist. [SC Radio](https://github.com/Fowlplaychiken/SC-Radio-Wingman) · [Flight Deck](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/layout/README.md)

## How do I play Flight Mix in SC Radio or select songs on my tablet?

In SC Radio 0.3.1 (also 0.3.0), add MP3 or WAV files to Wingman’s **Audio Library**, then select them under **SC Radio → Personal playlist**. Say “Play Flight Mix” or tap **Prev** or **Next** on the VerseMFD Radio console until Flight Mix appears, then tap **Tune**. If you see “Select songs,” check the playlist on the same assistant as Tablet controls. [Set up Flight Mix](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md#flight-mix)

## How do I stop Flight Mix or turn off SC Radio?

Say “Stop the music” or tap **Stop** on the Radio console. In SC Radio 0.3.1 (also 0.3.0) this ends Flight Mix playback. Use **Pause** instead if you want to resume. [Radio controls](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md)

## Why did Flight Mix change mood while mining or flying?

SC Radio 0.3.1 (also 0.3.0) favors calm music for mining, salvage and landing, cruise music for quantum travel and energy for combat when Wingman reports those states. Say “Set Flight Mix to calm,” “cruise” or “energy” to keep a mood, then “Follow my flight” to return to automatic choices. Without live readings, local playback continues. “More like this” and “Less like this” guide later picks. [Choose a mood](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md#flight-mix)

## Can I save the previous song in Flight Mix or record a live stream?

Say “Save this song” or “Save the previous song” in SC Radio 0.3.1 (also 0.3.0). Flight Mix keeps an exact local copy in favorites if the track is still available. Ask “List my favorites” and then “Play favorite one.” Only save music you can copy. Live radio gets a bookmark with the station and available title. SC Radio never records the stream. [Songs and bookmarks](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md#flight-mix)

## How do I turn off Flight Mix ads or sponsor breaks?

Say “Turn station spots off” or “Skip” to move past a break. Fictional sponsor messages in SC Radio 0.3.1 (also 0.3.0) are off by default. If enabled, they use Wingman’s configured voice, which can have a cost. The switch is separate from Radio Chatter. [Optional breaks](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md#flight-mix)

## Does Flight Mix need a music generator?

No. SC Radio 0.3.1 (also 0.3.0) plays your own tracks offline. An optional local studio can generate original instrumentals. It requires a compatible service, replay rights and an explicit budget. Generation is off by default. If a request fails, check its ID with the service before clearing the receipt. [Optional studio](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/studio.md)

## Can I play SC Radio without mpv?

SC Radio 0.3.1 (also 0.3.0, 0.2.11) includes Windows playback for Wingman AI 3.3.4 on Windows x64. Try a supported direct station or a local MP3 first. Install mpv for broadcast track names or sources that require it. YouTube and Twitch also need a resolver. A working radio panel can be connected even when a particular stream will not play. [Audio help](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md)

## Why is the song title missing from my radio display?

SC Radio 0.3.1 (also 0.3.0, 0.2.11) can play supported stations and local files on Windows x64 without a separate player. For broadcast song titles it needs mpv and readable station tags. SC Radio 0.2.9 and SC Radio 0.2.10 also rely on the source for titles. For your own music, enable Show personal song titles on paired displays. Files without tags stay unnamed. [Radio settings](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md#use-a-tablet)

## Why does SC Radio stay muted after switching stations?

Say “Unmute the music” or tap **Unmute**. SC Radio 0.3.1 remembers mute when you switch stations, change the volume or move between Flight Mix and a playlist. The music returns at the latest level. If the mix is paused between tracks, say “Resume the music.” [Radio controls](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md)

## Change radio volume on VerseMFD

Wingman Controls 0.1.3, Wingman Controls 0.1.4 and Wingman Controls 0.1.5 offer 20%, 40%, 60% and 80% volume presets. Use Lower or Raise for ten-point steps. Say “Set music volume to 35%” for an exact level. Muting keeps the chosen volume. SC Radio volume is separate from the assistant’s voice. [SC Radio](https://github.com/Fowlplaychiken/SC-Radio-Wingman)

## Lower or silence my radio during Discord calls

In SC Radio 0.3.1 (also 0.3.0, 0.2.11, 0.2.10), enable **Let the Discord voice panel lower music**. Start the [Voice Comms](https://github.com/Fowlplaychiken/VerseMFD-Discord-Voice#readme) companion on the PC running VerseMFD. In the Voice Comms 0.1.0 panel, choose Lower for one quarter of the current music level, Silence for zero, or Off. SC Radio fades back to your latest volume. Desktop audio mode includes Discord notifications. Your game volume stays the same. [Radio preferences](https://github.com/Fowlplaychiken/SC-Radio-Wingman/blob/NewRepo/docs/usage.md#use-a-tablet)

## Why does Voice Comms show audio instead of who is speaking on Discord?

Voice Comms 0.1.3 measures Discord playback by default. Voice Comms 0.1.2, Voice Comms 0.1.1 and Voice Comms 0.1.0 use the same audio indicator. Notifications count too. The meter cannot identify speakers or detect your microphone. Names need an [approved Discord application](https://docs.discord.com/developers/topics/oauth2#oauth2-scopes) and your consent. Mic and deafen controls need separate write access. Only allow controls on trusted displays because someone with panel access could unmute you. [Call view](https://github.com/Fowlplaychiken/VerseMFD-Discord-Voice/blob/NewRepo/docs/discord-access.md)

## How do I set up Voice Comms and start VerseMFD?

Extract the [Windows download](https://github.com/Fowlplaychiken/VerseMFD-Discord-Voice/releases/latest/download/Voice-Comms-Windows-x64.zip) and open **START HERE.html**. Voice Comms 0.1.3 is the Windows companion. Keep one Voice Comms 0.1.0 panel in VerseMFD. On first use, add **Voice Comms.vmfd** under **Add-ons → Add from a file** and start the module. Open **Start VerseMFD and Voice Comms.cmd** on the same PC. That launcher also ships with Voice Comms 0.1.2 and Voice Comms 0.1.1. [Windows setup](https://github.com/Fowlplaychiken/VerseMFD-Discord-Voice/blob/NewRepo/docs/packaging.md)

## Reconnect the Voice Comms panel when the companion is disconnected

Open VerseMFD and allow one Voice Comms 0.1.0 panel in Add-ons. Restart the companion with **Start Voice Comms.cmd** in the extracted Voice Comms 0.1.3 Windows folder. Waiting for Discord audio means the meter has no matching playback session yet. Use the desktop Discord app on the same PC. [Windows setup](https://github.com/Fowlplaychiken/VerseMFD-Discord-Voice/blob/NewRepo/docs/packaging.md)

## How do I recover a missed reminder in Enhanced Timers?

Ask “List my timers.” With Enhanced Timers 0.1.8, say “Run missed timer” or cancel the one you no longer need. A late reminder waits for your decision. If Wingman could not speak the notice, it can try again at the next start. Reconnecting a tablet keeps the existing countdown. [Timer help](https://github.com/Fowlplaychiken/wingman-enhanced-timers#readme)

## Set a flight timer, countdown or reminder

Tap 5 min or 15 min on Timers, or say “In ten minutes, remind me to check the refinery.” The timer panel shows the next countdown and a bar during its last minute with Wingman Controls 0.1.3, Wingman Controls 0.1.4 and Wingman Controls 0.1.5. A scheduled Wilma report checks the readings available when it runs. Use Enhanced Timers in place of Wingman’s stock Timer to avoid duplicate commands. [Enhanced Timers](https://github.com/Fowlplaychiken/wingman-enhanced-timers) · [Display controls](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/releases/tag/v0.1.12)

## Show Wilma warnings on the HUD or tablet

Enable the HUD and its information panel in Wingman. Turn on **Show warnings on Wingman HUD** in Wailing Wilma 0.1.179, Wailing Wilma 0.1.178 or Wailing Wilma 0.1.177. For a tablet, enable Wingman Controls in VerseMFD, ask “Check tablet controls” and open the Wilma panel. You can mute Wilma’s spoken warnings and keep the indicator visible. [Display setup](https://github.com/Fowlplaychiken/Wailing-Wilma/blob/NewRepo/docs/usage.md)

## Why did I hear a warning but see no warning on my tablet?

The display shows one current alert at a time. When the reading expires, the indicator clears. Tap **Last Alert** to recall the previous callout. Say “Wilma, data check” to check your inputs. A blank panel does not mean the ship is safe. [Alert history](https://github.com/Fowlplaychiken/Wailing-Wilma/blob/NewRepo/docs/usage.md)

## What do the Ship, Flight and Pilot warning lights mean?

The **Warning Lights** panel shows Wilma’s most urgent confirmed warning. The lamp tells you which group to check. Ship covers component faults, Flight includes atmospheric pressure and Pilot includes heat or cold exposure. Shield, Fuel and Threat have their own lamps. Read the message above the lights for the specific warning. [Display guide](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/layout/README.md)

## What do Component fault and Atmospheric pressure mean?

In Wailing Wilma 0.1.179, Wailing Wilma 0.1.178 and Wailing Wilma 0.1.177, **Component fault** is a ship warning for low component health or a failure. Check the engineering display to identify the part. **Atmospheric pressure** is a flight warning. It gives no reading of your suit oxygen. [Warning indicators](https://github.com/Fowlplaychiken/Wailing-Wilma/releases/tag/v0.1.177)

## Enable heat and cold exposure warnings on foot

In Wailing Wilma 0.1.179, Wailing Wilma 0.1.178 and Wailing Wilma 0.1.177, turn on **Heat and cold exposure warnings on foot**. The setting starts off. You need a screen reader that can read the warning on your own HUD. Exposure and damage are different stages. Outside temperature alone does not confirm either. [Screen reading and privacy](https://github.com/Fowlplaychiken/Wailing-Wilma/blob/NewRepo/docs/usage.md)

## How do I ask Wilma for my heading or flight instruments?

In Wailing Wilma 0.1.179, ask “My heading” or “Instruments.” For a missing reading, ask “Wilma, data check.” Check the pilot seat and live connection before relying on the answer. These requests read instruments and leave the controls alone. [Wailing Wilma voice requests](https://github.com/Fowlplaychiken/Wailing-Wilma/blob/v0.1.179/docs/usage.md)

## See current ship warnings or check the last alert

The Wailing Wilma panel shows a current warning even when Wilma is muted. Last Alert recalls a previous callout and can describe a condition that has cleared. Ask “Wilma, what did I miss?” for recent log events. An empty display alone cannot establish that the ship is safe. [Warning sources and limits](https://github.com/Fowlplaychiken/Wailing-Wilma/blob/NewRepo/docs/usage.md)

## What does a thruster warning light mean?

A thruster light reports an instrument warning. It does not establish the exact cause or prove a major torque imbalance. Check the current cockpit message and engineering display for details. Standby or missing data is different from an all-clear. [Wailing Wilma](https://github.com/Fowlplaychiken/Wailing-Wilma) · [Instrument display](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/layout/README.md)

## Does Wilma steer or deploy chaff and countermeasures?

No. Wailing Wilma reports warnings. It cannot fly, fire weapons or deploy countermeasures. The optional flight director can give heading and altitude cues when it has a route and a confirmed pilot seat. You remain in control and must check the terrain. [Wailing Wilma](https://github.com/Fowlplaychiken/Wailing-Wilma) · [Flight director](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#optional-flight-director)

## Why did the flight director stop after a seat change?

Wingman Navigation 0.1.22 (also 0.1.21, 0.1.20, 0.1.18, 0.1.17, 0.1.16, 0.1.15, 0.1.14, 0.1.13, 0.1.12) stops giving cues after a detected landing, seat change, jump or loss of flight data, even with GPS reminders off. Once you’re back in the pilot seat with fresh data and a current route, say “Start flight director.” You steer the ship. Check terrain clearance along the route. [Flight director settings](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#optional-flight-director)

## Set GPS for a surface waypoint or a Starmap route

For surface directions, ask Wingman Navigation to find a location in VerseGuide. Choose Directions, set your start and send it to VerseGuide Desktop. A saved bookmark opens its location. For the in-game Starmap, “Set my GPS to Lorville” needs the separate, calibrated SetRouteAI skill. Check the plotted route on the map. [Choose a destination](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#choose-a-destination)

## How do I calibrate the Starmap for voice navigation?

With SetRouteAI 3.2.0 enabled, focus Star Citizen and say “Calibrate Starmap.” Open your map and click the search bar. Type a destination in your current system and select its result. Click a blank spot above your ship or player icon. Close the map before asking Wingman Navigation to “Set my GPS to Daymar.” Check the route on the map. [SetRouteAI setup](https://github.com/astra-openclaw/wingman-set-route-ai/blob/a2a422daaa6f12bffcdc83cd7632ea7a939c178b/README.md)

## Refresh my GPS or update my location after a jump

Type /showlocation in Star Citizen chat to supply a new position. “Refresh my GPS” checks the available fix. Wingman Navigation can prompt you after a jump, seat change or completed job. It does not type the command. VerseGuide Desktop can send the position to your account. [Position and privacy](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#privacy-and-removal)

## How do I start, stop or turn off Auto GPS?

Connect VerseGuide, enable telemetry and take the pilot seat. In Wingman Navigation 0.1.22 (also 0.1.21, 0.1.20), say “Start auto GPS” and then “Confirm auto GPS” within 45 seconds. Say “Auto GPS status” or “Stop auto GPS.” Checks pause during jumps. Leaving the seat or losing its reading ends the session. Landing alone does not. [Auto GPS setup](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#auto-gps)

## Does Auto GPS type /showlocation for me?

No. Auto GPS checks VerseGuide’s latest fix or estimate at the chosen interval. It never types in chat. When you need a fresh fix, enter /showlocation in Star Citizen chat. The game copies your position to the clipboard for VerseGuide Desktop. A separate Read position shortcut can behave differently. [How positions update](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#auto-gps)

## How do I open the Wingman Navigation listing or fix a duplicate bridge?

With Wingman Navigation 0.1.22 (also 0.1.21, 0.1.20, 0.1.18, 0.1.17), say “Open the Wingman Navigation listing.” In VerseMFD 1.3.1, choose **Add to VerseMFD**, then review the module in **Add-ons → Modules**. Choose **Allow and start** to connect it. If two copies appear, keep the Marketplace copy, remove only the older local bridge and restart VerseMFD. Keep Wingman Controls and your layouts. Ask “Check navigation setup.” Waiting for game telemetry is normal when the game is closed. [Connect the bridge](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/v0.1.17/docs/guide.md#connect-the-bridge)

## Connect Wingman Navigation to VerseGuide

Install only one navigation bridge in VerseMFD for Wingman Navigation 0.1.22 (also 0.1.21, 0.1.20, 0.1.18, 0.1.17, 0.1.16, 0.1.15, 0.1.14, 0.1.13). For VerseMFD 1.0.13, look for an approved **Wingman Navigation** listing in Marketplace. In Add-ons, open Modules, review the bridge and choose **Allow and start**. Ask “Check navigation setup.” If the listing is unavailable, Desktop overlays and tablet controls still work independently. [How to connect](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#connect-the-bridge)

## Why does Wingman need the VerseGuide bridge if it already reads telemetry?

Wingman reads ship instruments. The bridge adds your selected VerseGuide route, turn guidance, arrival estimate and overlay status. Wingman Navigation 0.1.15 pauses these readings and flight cues when Wingman offers telemetry but its reader is off. The same setting applies to Wingman Navigation 0.1.22 (also 0.1.21, 0.1.20, 0.1.18, 0.1.17, 0.1.16). Only builds without a released reader can use the optional Wingman Flight feed. Tablet music and timers work independently. [Navigation and privacy](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#privacy-and-removal)

## VerseMFD says connected but Wingman can’t read navigation after a restart

“Connected” in VerseMFD confirms the local link to Desktop. Open **Connect** in VerseGuide Desktop and check your account. If it shows a pairing prompt, reconnect through the official site. Ask “Check navigation setup.” If Wingman still says it can’t read navigation, check the bridge’s Marketplace access. “Waiting for Star Citizen telemetry” means the link works and the game hasn’t supplied live data. Keep **Allow other PCs** off. [Connection checks](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#connect-the-bridge)

## Why can’t I hear spoken VerseGuide directions?

On VerseMFD 1.3.1, VerseMFD 1.0.12 and VerseMFD 1.0.13, spoken directions need an approved navigation bridge. Ask “Check navigation setup.” Confirm the account under **Connect** in VerseGuide Desktop, then check the Marketplace listing and the bridge permission in Add-ons. Desktop visuals and music controls work independently. On VerseMFD 1.0.11, use the compatible local bridge instructions. [Bridge setup](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#connect-the-bridge)

## Revision history

- 2026-12-28. Added Flight Mix, favorites, station breaks and Auto GPS. Setup links follow the current Windows release.

- 2026-12-27. Separated skill installation, the VerseGuide connection and flight director seat changes.

- 2026-12-27. Added the single setup download, missing skill checks and player options for SC Radio.

- 2026-12-26. Updated tablet and simulator help for Wingman 3.3.4, short instrument requests for Wilma and setup for the published navigation bridge.

- 2026-12-23. Added Wingman’s Other screens option and who can edit shared layouts.

- 2026-12-21. Added phone tab placement and steps to reopen a paired display.

- 2026-12-21. Added Wingman cockpit and simulator troubleshooting.
- 2026-12-21. Added GameGlass web setup, VerseMFD pairing and the Wingman telemetry setting.
- 2026-12-21. Added the account check for missing navigation readings after restart.
- 2026-12-21. Added HUD setup, warning meanings, exposure settings and navigation bridge checks.
- 2026-12-21. Added the combined Windows launcher, Starmap calibration and flight director restart steps.
- 2026-12-21. Added radio controls, Discord sound and voice permissions, warning displays, timers, navigation and independent screens.
