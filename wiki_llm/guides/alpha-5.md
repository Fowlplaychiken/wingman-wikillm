# Alpha 5.0

Reviewed 2026-12-27.

## What’s new in LIVE: launch, persistence and wipe

Game build: 5.0.0-LIVE

Cloud Imperium released Alpha 5.0 to the LIVE channel on December 18, 2026. Choose LIVE in the RSI Launcher. Nyx I debuts with Genesis planet tech. The release notes say Long Term Persistence (LTP) was preserved at launch and list 20,000 aUEC as the starting balance. There was no launch progress wipe. Check your own account in-game for its actual balance and inventory. [RSI 5.0 LIVE release notes](https://robertsspaceindustries.com/spectrum/community/SC/forum/190048/thread/star-citizen-alpha-5-0-live-release-notes)

## Nyx I, Genesis and Starchitect locations

Game build: 5.0.0-LIVE

Nyx I is the first released planet built with Genesis planet tech. Its surface includes forests, wetlands, deserts and cold regions. Starchitect places faction-owned points of interest such as farms, facilities, outposts and caves. Check the starmap for the location and your suit for local conditions. [RSI 5.0 LIVE release notes](https://robertsspaceindustries.com/spectrum/community/SC/forum/190048/thread/star-citizen-alpha-5-0-live-release-notes)

## Career Boards, Personal Contracts and the Starmap

Game build: 5.0.0-LIVE

On Nyx I, check hub boards for local Personal Contracts and Career Contract Boards in Guild Halls for faction jobs. Board offerings depend on location and reputation rank. The Starmap can track and untrack contracts and show their objective markers. [RSI 5.0 LIVE release notes](https://robertsspaceindustries.com/spectrum/community/SC/forum/190048/thread/star-citizen-alpha-5-0-live-release-notes) · [Detailed patch notes mirror](https://www.onlynuts.at/en/news/star-citizen-alpha-5-0-live-patchnotes-zu-build-13459838-6ed88e43)

## Surface mining, freight elevators and vehicles

Game build: 5.0.0-LIVE

Nyx I surface deposits follow the new geology. For hand mining, look in rock fields and on exposed rock. The update also changes freight elevators for contract delivery. The MISC Pelican is a single-seat cargo truck with a 2 SCU bed. CIG identifies reputation and the Deliver tool set to Levski contract as the in-game acquisition path. [RSI 5.0 LIVE release notes](https://robertsspaceindustries.com/spectrum/community/SC/forum/190048/thread/star-citizen-alpha-5-0-live-release-notes) · [Detailed patch notes mirror](https://www.onlynuts.at/en/news/star-citizen-alpha-5-0-live-patchnotes-zu-build-13459838-6ed88e43)

## Ship combat, controls and exterior audio

Game build: 5.0.0-LIVE

CIG rebalanced ship weapons, armor, shields and turrets for shorter small-ship fights and longer engagements against large ships. This describes the tuning goal. Actual fights depend on the ships and weapons involved. [RSI 5.0 LIVE release notes](https://robertsspaceindustries.com/spectrum/community/SC/forum/190048/thread/star-citizen-alpha-5-0-live-release-notes)

Many mode controls now toggle on button release, including doors and ports, mining, salvage, scanning and quantum travel controls. Check your active binding and changed state. Exterior ship audio also changed, including startup and landing. Use own-ship indications to confirm gear or touchdown. [RSI 5.0 LIVE release notes](https://robertsspaceindustries.com/spectrum/community/SC/forum/190048/thread/star-citizen-alpha-5-0-live-release-notes) · [Detailed patch notes mirror](https://www.onlynuts.at/en/news/star-citizen-alpha-5-0-live-patchnotes-zu-build-13459838-6ed88e43)

## Backpacks, armor and experimental VR

Game build: 5.0.0-LIVE

Armor can fit in a backpack if its volume permits. Backpacks cannot nest inside each other. Experimental VR adds a virtual theater, separate VR graphics settings and a redesigned body animation system. [RSI 5.0 LIVE release notes](https://robertsspaceindustries.com/spectrum/community/SC/forum/190048/thread/star-citizen-alpha-5-0-live-release-notes) · [Detailed patch notes mirror](https://www.onlynuts.at/en/news/star-citizen-alpha-5-0-live-patchnotes-zu-build-13459838-6ed88e43)

## Known issues: quantum routes, power and landing services

Game build: 5.0.0-LIVE

If a plotted quantum route crosses a star or an orbital marker will not calibrate, check the route and choose a safe alternative. Some ships lose their power pip allocation after shutdown. Check power before takeoff. If landing services are missing, wait for the hangar doors to close and reopen the mobiGlas app. [RSI 5.0 known issues](https://support.robertsspaceindustries.com/hc/en-us/articles/360056254754-Star-Citizen-Alpha-5-0-Known-Issues)

## Known issues: ship naming, bed logout and Levski hangars

Game build: 5.0.0-LIVE

Remove aftermarket equipment and customizations before naming a ship. The naming bug can delete equipped items. Bed logout on a carrier can despawn its docked fighters, with reports for the Idris, Polaris and Tyilui. At Levski, leave a friend's hangar before its owner leaves to avoid being moved under the station. [RSI 5.0 known issues](https://support.robertsspaceindustries.com/hc/en-us/articles/360056254754-Star-Citizen-Alpha-5-0-Known-Issues)

## Game Telemetry setup and passphrase

Game build: 5.0.0-LIVE

In Options, open **Comms, FOIP, VR & Head Tracking** and enable **Game Telemetry**. It is off by default. With **Local Services Access** set to **Local Only**, it listens on 127.0.0.1:2942. Give the passphrase to your local companion through its setup. Regenerating it disconnects current clients. Remote connections are unencrypted. **Game Telemetry Actions** is a separate setting and can stay off for read-only use. [RSI Telemetry API and setup](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/telemetry/)

## Telemetry data, seat and action limits

Game build: 5.0.0-LIVE

The official feed exposes pilot instruments, vehicle state and pilot seat, actor vitals and locomotion, and manned turret data when applicable. Available fields depend on the player's situation. Pilot-only instruments can be absent on foot or in a different seat. The SDK lists supported player-triggered non-combat actions, which require the separate Actions option. RSI limits actions to player-triggered use and prohibits gameplay automation. WikiLLM supplies reference material and has no direct game data. [RSI Telemetry API](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/telemetry/) · [RSI generated API reference](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/)

## What does INBOUND MISSILE mean on the HUD?

Game build: 5.0.0-LIVE

INBOUND MISSILE warns that a missile is coming toward your ship. The MISL indicator reports that warning. It gives no impact countdown. A symbol or a digit beside the text needs its own explanation for the current build. [RSI warning lights](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/vehicleannunciator/)

## What does LAUNCH MISSILE mean on the HUD?

Game build: 5.0.0-LIVE

LAUNCH MISSILE labels your own launch control. The label alone cannot confirm a launch or an incoming threat. For a missile heading toward your ship, check the separate MISL warning. [RSI warning lights](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/vehicleannunciator/) · [Alpha 5.0 cockpit example at 04:56](https://www.youtube.com/watch?v=EotWJxdHR4o&t=296s)

## Is a red radar light a missile warning? RADR and MISL

Game build: 5.0.0-LIVE

RADR is the radar and sensors indicator. MISL is the incoming missile warning. A red radar light alone cannot confirm an inbound missile. HIT is a separate projectile hit indicator. [RSI warning lights](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/vehicleannunciator/)

## What do the decoy and noise numbers on the Idris mean?

Game build: 5.0-PTU

Read the grouped digits after each label as one number. In this Idris cockpit, DECOY reads 122 while NOISE drops from 34 to 32. A separate 2 appears farther right on each row. Leave that digit out of the remaining charge count. These are example readings from one ship. [Idris countermeasure display at 01:08](https://www.youtube.com/watch?v=WLAigVZ1rSA&t=68s) · [RSI pod fields](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/countermeasures/)

## How do I tell the type of an incoming missile?

Game build: 5.0.0-LIVE

The incoming missile warning tells you that your ship has raised an alert. The warning light (`misl`) cannot identify the seeker, give the missile’s range or predict time to impact. The type shown beside a countermeasure count describes a pod on your own ship. [RSI warning lights](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/vehicleannunciator/) · [RSI countermeasure pods](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/countermeasures/)

## How do countermeasures work and when should I deploy them?

Game build: 5.0.0-LIVE

Decoys are flares that distract infrared seekers. Noise is chaff that disrupts radar tracking. The warning gives no countdown, so it cannot tell you exactly when to deploy or whether a countermeasure worked. [RSI countermeasure types](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/enums/countermeasures-countermeasuretype/) · [RSI warning lights](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/vehicleannunciator/)

## How many countermeasures do I have left?

Game build: 5.0.0-LIVE

Check the remaining charges on your ship. Each countermeasure pod reports its own type and amount. Keep decoy and noise counts separate. A missing reading leaves the count unknown. WikiLLM has no live inventory. [RSI countermeasure pods](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/messages/countermeasures/) · [RSI countermeasure types](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/api/sc-game-telemetry-v1/enums/countermeasures-countermeasuretype/)

## StarDeck telemetry actions on Elgato Stream Deck

Game build: 5.0.0-LIVE

RSI's free StarDeck plugin shows instruments such as fuel, boost and warning lights. Get it from the Elgato Marketplace. RSI lists Windows 10 or later and Stream Deck 7.1 or later. Enable Game Telemetry for readings and Game Telemetry Actions for buttons or dials that send actions like landing gear or lights. Enable telemetry debug info to display game performance statistics. [RSI StarDeck](https://developers.robertsspaceindustries.com/resources/streamdeck/) · [RSI StarDeck options](https://developers.robertsspaceindustries.com/resources/streamdeck/options/) · [RSI StarDeck setup help](https://support.robertsspaceindustries.com/hc/en-us/articles/45890973872663-StarDeck-Using-Stream-Deck-With-Star-Citizen)

## Copy your account and launch PTU

Game build: 5.0-PTU

To connect, open Public Test Universe in your RSI account settings and copy your account to PTU. Select PTU in the launcher to install or update the test client. [RSI test server guide](https://support.robertsspaceindustries.com/hc/en-us/articles/115013195927-Public-Test-Universe-PTU-FAQ)

## PTU progress, credits and ships

Game build: 5.0-PTU

Progress and credits earned on PTU stay on the test server. They won’t transfer to LIVE. When you copy your account, ships and equipment go across to PTU, but rentals and UEC do not. [RSI test server guide](https://support.robertsspaceindustries.com/hc/en-us/articles/115013195927-Public-Test-Universe-PTU-FAQ)

## PTU overview and reporting bugs

Game build: 5.0-PTU

PTU is a separate test environment. Builds change frequently, so include your exact build and reproduction steps when reporting a problem to the Issue Council. [RSI test server guide](https://support.robertsspaceindustries.com/hc/en-us/articles/115013195927-Public-Test-Universe-PTU-FAQ) · [RSI bug reports](https://support.robertsspaceindustries.com/hc/en-us/articles/115009643527-Bug-Reports-Using-the-Issue-Council)

## How do I enable Wingman telemetry after an update?

Game build: 5.0.0-LIVE

In Wingman AI 3.3.4, check **Settings → Star Citizen → Telemetry** and review the data-sharing prompt. Enable it if you agree. Wingman finds the existing game passphrase automatically. If it cannot find it, use **Advanced → Game passphrase**. Keep it out of chat. For a new connection, **Set up** enables telemetry for every installed game version. Restart a running game and spawn. **Game actions** can stay off for read-only use. Wingman 3.3.2 required a fresh opt-in and manual entry for existing pairings. [Wingman telemetry setup](https://github.com/ShipBit/wingman-ai/blob/3.3.4/docs/star-citizen-telemetry.md#setup)

## Why can VerseMFD show telemetry when Wingman cannot?

Game build: 5.0.0-LIVE

VerseMFD and Wingman can have different telemetry connections. Wingman 3.2.16 lacks the native instrument feed. Wingman 3.3.2 and Wingman 3.3.4 have their own reader. Check **Settings → Star Citizen → Telemetry**, then ask “Wilma, data check” after spawning. Wingman Flight supplies limited seat and travel context only on builds without a released reader. [Wilma’s instrument requirements](https://github.com/Fowlplaychiken/Wailing-Wilma/blob/NewRepo/docs/usage.md) · [Wingman Flight](https://github.com/Fowlplaychiken/SC-VerseMFD-Wingman-Module/blob/NewRepo/docs/guide.md#which-add-on-do-i-need)

## Revision history

- 2026-12-27. Distinguished the launch control, inbound banner, radar light and grouped supply counts.
- 2026-12-27. Explained what an incoming missile warning and the remaining countermeasure counts can tell a pilot.

- 2026-12-26. Updated Wingman 3.3.4 passphrase detection, the manual fallback and the separate Game actions setting.

- 2026-12-23. Added the Wingman opt-in and steps for a game already paired to another companion.

- 2026-12-21. Distinguished a connected VerseMFD panel from Wingman instrument support.

- 2026-12-19. Added December 18 LIVE release scope, December 19 known issues and released telemetry and StarDeck references. Kept PTU account and reporting guidance under its own channel.
- 2026-12-14. Added the Alpha 5.0 roadmap preview and PTU setup.
