# Changelog

## [Unreleased]
### Added
- _Nothing yet._

### Changed
- _Nothing yet._

### Fixed
- _Nothing yet._

## [2.0.0-beta.28] - 2026-12-28

Names on the wall are back to full size, Rack is readable, and the settings pages are quieter. It
includes everything in beta.27, so there is no need to install that one first.
### Changed
- Settings use the board's own typeface, plain labels instead of spaced capitals, shorter help text
  without emoji, and one style of wording for buttons.

### Fixed
- **Names on the wall are full size again.** Since beta.13 each name took the role line's style: about
  half size, dimmed, and inside a dark pill that was hard to read on amber and green.
- **Rack no longer draws the role over the device name**, its status edge carries the status colour, the
  antenna meter sits in its row, and the readings line up from strip to strip. Pocket gets the same edge
  and a quieter role.
- **The battery no longer covers the signal lines** when twelve cards share one row.
- **Signal readings keep updating after a slot changes between a microphone and an in-ear.**
- Settings: ticked boxes show their tick again, and the empty receivers list is no longer a white box.

## [2.0.0-beta.27] - 2026-12-28

Mics can change hands during a service, and the board moves itself on to the next one. It also
carries the fixes from an audit of the whole project, several of which could blank the wall or lose
its settings. None of it has run on real receivers yet, so try it on a day without a service.
### Added
- **Mic handoffs, driven by Planning Center Live (#122).** A slot can carry a chain: "slot 7
  goes to whoever is scheduled in *One Last Thing* when Live reaches the item *One Last
  Thing*". Set under Live options → Mic handoffs, for every rule set or just one, so a special
  service can pass mics around differently from a Sunday. Before the switch the card shows
  "next: …"; with Live not running it stays on the slot's own person. Display only: the sync
  still writes each slot's own assignment, so a re-sync never undoes a handoff, and people a
  chain hands a mic to no longer count as unmatched.

### Changed
- **The board moves on to the next plan by itself once a service is over.** On 2026-11-29 the
  venue board was still showing the previous Sunday's plan the next Sunday morning, Live strip
  and all, because nothing ever advanced it. When the watched service has ended, the watcher
  now names the soonest upcoming plan across the service types the board follows (new:
  Matching → *Services this board moves between*, so a Wednesday youth night comes before next
  Sunday), and where automatic sync is on it syncs that plan. A plan with nobody scheduled is
  never applied, so a "No Worship" week cannot empty the board, and never passed over either: the
  board asks again every 15 minutes until the plan has people or its date passes. After a restart
  the board picks up the soonest plan the same way instead of having no plan at all.
- **Lint can fail a build.** It was set to carry on, so errors piled up unseen.
- Removed three Google packages, two front-end packages and some server code that nothing used.

### Fixed
- **Saving while the receivers reload no longer wipes `config.json`.** A save empties and reloads
  the settings over two seconds; a second save in that window wrote the empty ones.
- **A blank channel name on one receiver no longer freezes every board.**
- **Renaming a group no longer blanks other boards showing it.** They copied a channel list the
  rename never sent.
- **Only photos and videos are served from the background folder.** Any file in it used to be, and
  the folder can be changed without a login.
- **A receiver message split across two network reads is put back together** instead of showing
  half a name, and a receiver that closes its connection is marked as gone at once.
- **On Windows, losing every receiver no longer stops the board reading them until a restart.**
- **A sync that overlaps a receiver save writes to the channels now on the board**, not to the
  ones the save replaced.
- **Docker installs can discover receivers.** The image was missing the list of Shure models.
- **A background folder given with `-b` that disappears no longer stops the server**, and the
  folder is read at most every ten seconds rather than once a second for every open board.
- **Names are shown as text, never run as HTML**, on the cards, the group list and in Planning
  Center messages.

## [2.0.0-beta.26] - 2026-11-29

A same-morning fix for the live strip, cut between two services. Checked against the venue's own
Planning Center account with Live running, so the strip asks where Planning Center actually
answers.
### Fixed
- **The live strip reads the live position from the right place.** Checked against the venue's
  own account on 2026-11-29 with Live running on the Message: `.../live/{id}/current_item_time`,
  the path beta.25 moved to, is a 404, and Planning Center's own link is
  `.../live/current_item_time`. The strip now follows the link the Live record hands back, takes
  the item's title from the running order when Planning Center does not include it, and falls
  back to the item times Live stamps inside the service window. Planning Center's answer is
  logged once per plan.
- **The watcher no longer stops after the first service of the morning.** A plan was treated
  as finished when *any* of its times had been ended in Live, so a 9:30 service ended in Live
  stopped the watch with an 11:00 still to come. Now only the last time counts.

## [2.0.0-beta.25] - 2026-11-21

Planning Center automation that works as designed, and a board that is honest about what it
cannot see. Automatic sync runs for the first time, the live strip finds the live position, and
the log stops filling with noise, so a receiver dropping out or the photo folder blinking out
now leaves a readable line instead of being buried.
### Added
- **A receiver coming and going is in the log.** "Receiver 10.100.50.55 (qlxd) stopped
  answering", then "is answering again after 12s". The log's device view was empty after five
  days on the venue board, so a dropout in a service left no trace.

### Changed
- **A slot with no receiver says so.** It carries a "No receiver" chip and a dashed edge, and
  draws no battery, sparklines or figures that could be taken for a reading. It used to look
  like an ordinary quiet channel (#186).
- Electron 43.8.1, with fast-uri and undici bumps.

### Fixed
- **A board that loads while the background folder blinks out keeps its faces.** On the venue
  board the folder is a Google Drive mount that went missing for a few seconds twice in one week,
  and every board that loaded then got no photos until it was reloaded. The board now serves the
  last listing of the folder until it is back, and logs the outage once (#183).
- **The status bar no longer sits over the first row of cards.** The rule that makes room for it
  had never applied: `.fullHeight` zeroed all padding with `!important`, not just Bootstrap's
  side gutter. The space the bar needs used to be left empty at the other end of the screen
  instead (#300).
- **The three fault lines on a card in error no longer overlap.** They were placed at offsets
  20px apart with 24px lines; they are now stacked in flow (#286).
- **A board closing no longer writes an error to the log.** Every update sent to a board that
  had just gone away logged "Task exception was never retrieved" with a traceback: 815 of them
  in three days at the venue.
- **The live strip asks Planning Center for the live position at the address Planning Center
  documents.** It never showed what was live, even with somebody driving Live. It asked for
  `plans/{plan}/live/current_item_time`, but the item times sit under the plan's Live record
  (`.../live/{live_id}/current_item_time`). Every request came back "not found", and the strip
  read that as "Live not running". The board now looks up the Live record once per plan, under
  the plan's service type, and logs which address answered.
- **An automatic sync refreshes the plan that is on the board, with the rules that put it
  there.** The watcher checked the plan you last synced, but the sync it started worked out
  "next plan" and the rule set all over again. A plan picked by hand, or a hand-picked rule set
  such as Christmas Eve, could be swapped mid-service for whatever "next" and the calendar said.
- **"Next plan" never falls back to the oldest plan.** With nothing upcoming in a service type,
  the last fallback asked Planning Center for plans with no date filter, which lists them oldest
  first, so a sync could quietly load the church's very first plan. It now says no upcoming plan
  was found.
- **Automatic sync actually runs.** It never had: the watcher did not keep the version of the
  plan it saw, and the automatic sync needs that to know which change it is acting on. On the
  venue board a plan read "changed in Planning Center" for 41 hours with automatic sync on, and
  nothing synced.
- **"The plan has changed" is logged once per change, not on every check.** Repeated every two
  and a half minutes, it filled 986 of the 1,000 lines the log keeps and pushed out everything
  else.
- **The board backs off when Planning Center says "too many requests".** A 429 used to be just
  another failed request: the roster search kept going through every service type, keeping the
  account limited for longer, and the operator could be told nobody was scheduled. The board now
  waits as long as Planning Center asks (`Retry-After`, 20 seconds if it doesn't say) without
  sending anything, and says "try again in about N seconds".

## [2.0.0-beta.24] - 2026-10-22

### Changed
- **"This week's plan" opens as a panel beside the menu, like everything else on the
  administration page.** It was the one item that took over the whole screen and hid the board
  behind it — a different way of getting around for one entry in a list of six, which is why its
  appearance kept drifting away from the pages around it. Closing it now puts you back where you
  were instead of reloading the board.

  ⚠️ Nothing about how it works has changed. Same controls, same order, same behaviour.

- **A long settings panel scrolls instead of squashing what is inside it.** On any panel taller
  than the space available, blocks were being compressed rather than scrolled — on "This week's
  plan" the explanation under "Remember each person's position" ran down over the buttons beneath
  it. Every panel scrolls properly now; it only ever showed on the longest one.

### Fixed
- **Several boards no longer cost several times the Planning Center allowance.** The service strip
  asks Planning Center where the service has got to every fifteen seconds, and every open board was
  asking separately — three boards meant three times the requests, all day, for the same answer.
  They now share one answer, so the cost no longer grows with the number of screens.

  ⚠️ The strip is no less current: the shared answer is never more than one refresh old, and a
  sync still updates it immediately so a new plan is never reported as the old one.

## [2.0.0-beta.23] - 2026-10-22

Two things the board was saying that were not true, both found by reading the board in the
Green Room while it was running.

### Fixed
- **The board no longer says "Cannot reach Planning Center" when it can.** The service strip
  asks Planning Center where the service has got to. On a plan nobody has started Live on —
  which is most plans, most of the time — Planning Center answers "there is no live position",
  and the board reported that as a failure to reach it. It said so on the wall, refreshed every
  fifteen seconds, and wrote a warning into the log each time: 129 of them in eighteen minutes.

  It now says **"Live not running"**, which is what is actually true, and the log stays quiet
  about it.

  ⚠️ A real problem — a rejected token, a network that is down — still says "Cannot reach
  Planning Center". That distinction is the whole point of the strip.

- **A microphone switched off lets go of the board after two minutes.** It used to hold its last
  battery and status for **thirty**, so a channel somebody had turned off half an hour ago could
  still be showing a good battery. Reported from the venue as a channel that looked stuck.

  ⚠️ The pause is deliberate and still there: switch a pack off between segments and the name and
  status stay up, so a board does not blank mid-service every time somebody sets a microphone
  down. Two minutes covers that; thirty covered the rest of the evening as well.

## [2.0.0-beta.22] - 2026-10-21

The last Planning Center screen that still looked like the old application.

### Changed
- **"This week's plan" is in the 2.0 look.** Choosing a plan, previewing, syncing, loading people,
  assigning them to slots and reading the log all sat in a screen that had never been restyled —
  pale bordered boxes, centred headings and blue-and-green Bootstrap buttons, one tap from the
  board. It now matches the administration page beside it: the same surfaces, the same quiet
  headings, the same buttons, with the one control that empties the board marked as the only
  destructive thing on the screen.

  ⚠️ Nothing about how it works has changed. Every control is the same control, in the same
  order, doing the same thing.

- **It uses the whole screen.** The panel was capped at 960px wide, which on a 1920px television
  left half the screen empty and pushed the log off the bottom. The explanations still wrap at a
  comfortable reading width rather than stretching across the wall.

- **The opening note no longer points somewhere that does not exist.** It read "The only part most
  weeks need. Everything else is under Setup below" — but there is no Setup below any more, and
  since the previous release this is the last item in the Planning Center list rather than the
  first. It now says where its settings live.

## [2.0.0-beta.21] - 2026-10-18

beta.20 put the new Planning Center panes on the board and they looked wrong — some of them
were still wearing the old styling, and one control that should have been unavailable was not.

### Fixed
- **The Planning Center panes match the rest of the administration page.** Four of the pieces
  added in beta.20 had no styling at all, so they rendered as plain browser defaults beside
  panes that had been restyled for 2.0 — and the status lines under "What happens on its own"
  drew a row of stray characters in front of every line. The cards, the status lines and the
  button rows now use the same shapes, spacing and colours as every other pane.

- **"Sync Now" is no longer clickable on a board with no Planning Center connection.** The
  Preview Sync and Sync Now buttons, and the "Check again" button beside the watcher status,
  sat just outside the part of each section that is switched off when there is no connection.
  Everything around them was greyed out and inert; those three were live.

  ⛔ Nothing could come of pressing them, but a sync button that answers on a board with no
  account attached is the wrong promise to make.

- **The watcher status reads as a list again.** It was being drawn inside the button row, so
  it appeared beside "Check again" rather than above it.

### Changed
- **"This week's plan" now sits at the end of the Planning Center list, and is unavailable
  until the board is connected.** It was first, on the reasoning that it is the only part most
  weeks need — true of a board already set up, and wrong for the board in front of somebody
  setting one up. Every other item in that list is a prerequisite for it.

  ⭐ The list now reads as the job: connect, say how names match, add rules if the week needs
  them, decide what happens unattended, then run it.

  ⚠️ It is shown and marked "Needs a connection" rather than hidden, so a board that is not
  connected yet does not look like a board missing a feature.

## [2.0.0-beta.20] - 2026-10-18

Three things the board was getting right and then describing wrongly — or not describing at all.
Two of them were found by reading the board in the Green Room rather than by any test.

### Fixed
- **The channel count bar is no longer hidden underneath the service strip.** Put both of them at
  the top and the service strip was drawn straight over the channel count, which was invisible —
  not behind the board, but underneath its neighbour. The two had always been pinned to the same
  edge: the bottom of the screen had a rule keeping them apart and the top never got one. Both bars
  now stack, and the cards start below both of them.

  ⚠️ The gap each bar reserves is measured from the strip as it is actually drawn, because its text
  scales with the board — on a television it is taller than any fixed number written in advance.

- **A sync that leaves a channel alone because somebody is on two positions now says so everywhere.**
  beta.19 added that explanation to the row-by-row diff. The three summaries an operator actually
  reads had not been told about it, and each got it wrong differently: the line above the diff called
  it *"claimed by two people"* — directly above a row naming one person — an automatic sync said
  nothing at all about it, and nothing raised the flag that asks somebody to look.

  ⛔ That last one is the one that mattered. On a board that syncs by itself, an automatic sync
  would report *"nothing on the board needed changing"* while a channel sat unassigned.

- **A sync that writes nothing because it is holding a channel back no longer claims the board was
  already correct.** "Nothing needed changing" and "nothing was written" are different statements,
  and only one of them was true.

### Added
- **Every Planning Center section can show what its own settings would do.** Matching has had a
  worked example against a real plan since 2.0 began; the sections that *override* it had nothing,
  so the one thing a rule set exists for — being different — was the one thing you could not see.
  Rule sets now resolve each set against the next plan, Calendar & automation says what will happen
  if nobody touches anything, and Matching carries the Preview Sync and Sync Now buttons so you can
  act on what the example just told you.

  ⚠️ The automation panel reports the watcher's own state rather than the settings above it. A board
  set to watch every 120 seconds is doing nothing at all until a sync has run since it started, and
  until now every setting on screen read "on" while nothing happened.

## [2.0.0-beta.19] - 2026-10-18

A follow-up to beta.18: the board was making the right decision and keeping the reason to itself.

### Fixed
- **A sync now tells you which slots it left alone because somebody is scheduled twice, and why.**
  beta.18 stopped writing one person's name onto two channels, which was the point — but the
  explanation only reached the row-by-row diff. The summary an operator actually reads said nothing,
  so a slot appeared to have been skipped for no reason. It now says, in the preview and after a
  sync: *"Slot 7 would be left alone — Christian Nuckels is on Welcome and Vocal 1, which is more
  radios than one person carries. They are kept on slot 1."*

  ⚠️ It is listed separately from channels two different people are claiming. Those are two
  different problems: one has a second person to go and ask about, and this one does not.

## [2.0.0-beta.18] - 2026-10-18

When somebody is scheduled for two things on the same plan, the board used to put their name on
both channels without a word — and whoever was on one of them lost their microphone.

### Fixed
- **Somebody scheduled twice no longer takes a channel from somebody else.** If a person is down for
  two positions on a plan, the board worked out a channel for each and wrote their name to both. The
  person already on one of those channels was simply replaced, and nothing in the preview, the log
  or the board said it had happened — the existing check looks for two people wanting one channel,
  and this is one person wanting two, which is the other way round.
- **A sync now says which kind of slot it left alone, and why.** Every skipped channel was described
  as "claimed by two people", which is wrong for this case and sends you looking for a second
  person who is not there. It now reads, for example, "Christian Nuckels is on Welcome and Vocal 1".

### Added
- **Two radios for one person, where that makes sense.** A handheld and an instrument pack, or a
  headset and an instrument pack, are ordinary and both channels are filled in. What is not possible
  is two voices at once — nobody carries two handhelds, or a handheld and a headset — and that is
  the case the board stops and reports.
- **When the plan asks for something impossible, the radio somebody already has is kept.** If they
  are on one of those channels already, that is the one they keep; the other is left for whoever is
  genuinely scheduled to it. If they are on neither, both are left alone rather than guessed at.
- **A `Carries` setting on each receiver channel** — Handheld, Headset, Instrument or In-ear — in the
  Receivers section. The hardware cannot tell you this: a bodypack is a headset on somebody's face
  or a pack on a guitar, and the receiver reports the same thing either way. Setting it is what lets
  the board tell two headsets (impossible) from a headset and a guitar (ordinary).

  Leave it blank and nothing changes: the board goes on reading the "HH-"/"BP-" labels as before.

## [2.0.0-beta.17] - 2026-10-18

The RF figure, the audio level and both trend lines were being covered up — on every card, in every
arrangement, by a stripe the board was drawing on top of them.

### Fixed
- **The status stripe no longer covers the signal rows.** The coloured block under the person's name
  was being drawn over the AF and RF figures and their trend lines, leaving the two labels with
  nothing after them. It had been doing this on every card since the figures moved into the drawer;
  it was only visible on a channel with a transmitter actually switched on, because a channel
  without one takes the same colour as the card behind it. The stripe is now a thin rule with a
  place of its own, and nothing it can sit on top of. If you turned **Status stripe** off to get the
  numbers back, you can turn it on again.

### Changed
- **The battery and the time remaining have moved** out of the band under the person's name, into
  the space beside the audio and RF rows. That space was empty — the trend lines are a fixed width
  — and the band now carries the person alone.
- **The battery changes colour as it empties.** Amber when the transmitter wants replacing, red when
  it is nearly flat, and the red flashes so it can be found across a wall of twelve cards. It uses
  the same thresholds the card colour already uses, so the two can never disagree. The flash is off
  for anyone whose system asks for reduced motion, and the time beside it stays in plain ink: on
  this card colour means state, and a figure is a fact.
- **`Status bar` is now called `Channel count`.** Three rows in the panel began with "Status" and
  did three unrelated things; this one is not about channel status at all, it reports how many
  channels are showing. Where it sits and what it does are unchanged.

### Internal
- The README's card picture is rendered by the board itself rather than drawn, so it cannot drift
  from the product again, and `config/backgrounds/` — where a venue's own photographs are kept — is
  no longer eligible to be committed.

## [2.0.0-beta.16] - 2026-10-17

The frequency was being painted over. It had been on every card, in every arrangement, since the
figures moved into the drawer — and it took a photograph of the board to find, after a hundred and
eighty measured arrangements had all come back clean.

### Fixed
- **The frequency is no longer cut in half by the antenna bars.** The two small bars at the foot of
  each card are positioned against the bottom of the card rather than taking their place in the
  row, so nothing was keeping room for them — and they were drawn on top of whatever ended up
  underneath. That was the frequency, by about four pixels of its height, on every card and in every
  arrangement. The space is now reserved from the same measurement that sizes the bars, so the two
  cannot come apart again. The card does not get any taller; the drawer absorbs it.
- **The figure row no longer sits slightly below its own line.** Its line spacing was set to exactly
  the size of the type, which puts the bottom of the digits just past the box they are laid out in.
  Harmless on its own, and half of how the bars reached them.

### Changed
- **Fit now says that it chooses its own columns.** Fit fills the screen with the grid that suits
  it, so a column limit has nothing to do while Fit is selected — but the control sat there looking
  live and said nothing, which reads exactly like the limit being ignored by mistake. It now says
  so, in place, and **your limit is kept** rather than quietly reset: switch to Grid, Side by side
  or Stacked and the number you chose is still the number in force.

### Internal
- Three repairs to the arrangement sweep added in beta.15, each found by running it against a real
  board. It reported a clean pass while measuring cards the board was not showing, because the
  layout had not run; it could not see text cut off inside a card, only text escaping one; and when
  comparing two arrangements it was not holding the status bar, the live strip or the channel
  details steady, so it reported differences that were simply those settings doing their job. All
  three were the same fault in different clothes — reporting clean on something it could not see —
  and each now fails loudly instead.

## [2.0.0-beta.15] - 2026-10-17

The status colour appears in one place again — and the thing that found out why is the more useful
half of this release.

### Fixed
- **The status colour is drawn once, wherever you put it.** With the channel details hidden, the
  colour was washing the whole card *as well as* the band or the edge rail, which is why it looked
  so large and why Edge rail appeared to draw it twice. With the details shown, the opposite was
  true and *Whole card* painted nothing at all. The card's background was being decided by two
  things that disagreed, and which one won depended on a setting that has nothing to do with colour.
  Whichever way the board is set, each of the three choices now puts the colour in exactly one
  place.

### Added
- **A way to check every arrangement of the board at once.** Seven settings, three or four values
  each — several thousand boards, far more than anyone will sit and click through. The board can now
  walk them itself, look at what it actually drew, and report the combinations that came out wrong.
  ⭐ It found the fault above on its second run, in a setting nobody thought was involved. ⚠️ It
  puts the board back the way it found it, and is meant to be run on the real screen rather than a
  copy of it — every recent wrong guess came from reasoning about a board nobody was looking at.

## [2.0.0-beta.14] - 2026-10-17

Two faults found by running the previous build on a wall, one of which that build introduced.

### Fixed
- **Switching on a transmitter no longer takes cards off the board.** A channel coming to life could
  leave the board showing fewer channels than it has, holding on one page and reporting that a
  channel needed attention. The strip kept clear for that message was being sized from the message
  itself, so the longer wording that arrives with trouble made the strip taller, which left less room
  for cards, which is what made the board start paging — and paging is what kept the longer wording
  on screen. The strip is a fixed size again and the message now fits it, trimmed if it must be.
  ⚠️ Introduced in the previous build while fixing that same strip overlapping the cards. The
  overlap stays fixed.
- **Renaming a group keeps the new name.** The name was always being saved — it reached the server
  and was written to disk every time — but the screen was redrawn from a copy held in memory that
  nothing had updated, so reopening the section put the old name back over it. Which looks exactly
  like a rename that did not take.

## [2.0.0-beta.13] - 2026-10-17

What a slot is **for** now appears on its card, and the words used for it are the same words
everywhere else. Cut so both can be looked at on a wall, along with two strips that were sitting on
the cards rather than beside them.

### Added
- **A slot's role is on its card**, under the radio's name: `HH-7` and beneath it `Welcome`. The
  radio answers *which handheld is this*; the role answers *what is it for*, which is the one an
  operator setting up a service is reading. ⚠️ A slot with no role of its own shows nothing rather
  than repeating the radio's name underneath itself.
- **Guidance on photographing the team**, in the README and beside the filename list in Backgrounds.
  A card is always taller than it is wide, and a portrait photograph fills one exactly — the board
  will never cut a face off, but a picture taken for the shape of the card needs no rescuing.

### Changed
- **Every label on a slot says one thing, and says it everywhere.** Six fields had ten names between
  them, and two of those names were attached to the wrong field: the column headed *Device id* held
  the role, while the radio's actual id sat in the column beside it — and the empty box offered the
  radio's name as a suggestion, teaching the confusion to anyone setting a board up. The role itself
  answered to three names at once, one of which was *Position*, which is also what the Planning
  Center field is called.
  It is now **Device**, **Role**, **Person** and **Plan position**, in every pane. *Extended Name* is
  gone from the screen; it was a storage key on display, and the same field was already called
  *Person* one pane away. ⚠️ Only the words changed — what is stored, and what Planning Center
  matches on, is untouched.

### Fixed
- **The service strip and the status bar sit beside the cards, not on them.** Each was positioned
  against a fixed allowance while the board reserved what it had actually measured, so the two
  disagreed — the status bar landed inside the service strip, and the difference between the guess
  and the measurement showed up as a gap along the bottom. Both now read the same measured height,
  and the status bar's own strip is the greater of its reserve and the height it really needs.

## [2.0.0-beta.12] - 2026-10-17

⛔ **Install this one by hand.** A board running any earlier beta cannot be offered it, for the
reason this release fixes — see the first item. Once this build is on, the update channel works
again by itself.

Cut to clear the way for the previous build's test rather than to add anything. beta.10 changed how
every photograph is drawn, and then a strip was found sitting across the cards it was meant to be
judged on — so this gets the chrome off the pictures first.

⚠️ **There is no beta.11.** It was tagged and built, and the fault below was found before it was
published; everything intended for it is here.

### Fixed
- **The update check could not count past nine.** A board running beta.9 was told it was up to date
  and offered nothing — not beta.10, not beta.11, and not the finished 2.0.0 when it comes. Versions
  with a suffix were compared as plain text, and as text `beta.9` sorts *after* `beta.10` exactly as
  `9` sorts after `1`. Every comparison before the betas reached double figures happened to agree
  with that ordering, so this had been waiting since the first one and broke on the day the counter
  rolled over.
  ⭐ Found while working out why the newest build could not be seen on the releases page — which has
  the same cause and is not ours: that page is not ordered newest-first either.

- **The service-position strip no longer overlaps the cards.** It is pinned to the foot of the screen
  and drawn over the board, and the only thing making room for it was a fixed allowance the layout
  never knew about — so the rows were sized for the whole screen and the last one ran on underneath
  it. The strip is now measured and the board stops short of it, with the space reserved and the
  space left over coming from the same number so they cannot disagree.
  ⭐ The same fault was found and fixed for the paging bar three builds ago, in the same piece of
  arithmetic; its neighbour was left alone. ⚠️ Measured rather than allowed for, because the strip's
  text grows with the board — on a television it is taller than the allowance it used to be given,
  so even correct arithmetic around a fixed figure would have come up short.

### Changed
- **The status bar says something when it is switched on.** It keeps a strip clear so that a board
  paging through its channels never covers the last row, but it only ever drew anything *while*
  paging — so on a board that shows everything at once it reserved space and left it empty, and Top
  and Bottom were indistinguishable. It now says what the board is showing, which is the question it
  exists to answer, in the one case where the answer is simply *everything*.
  ⚠️ Quieter than the paging bar on purpose: a standing reassurance rather than an event.

## [2.0.0-beta.10] - 2026-10-17

A short build with one job: put the photographs right on the wall. The previous build was judged on
a real screen and the verdict was that the board zooms into every picture and cuts people's faces
off at the sides — so this is cut to be looked at, not read about.

⛔ **That was not a bug, it was arithmetic, and it is now measured.** 33 of the venue board's 38
background photographs are 1920×1080. At twelve columns the space a photograph gets is 160×861, and
filling that space scaled the picture by its height and threw **688 pixels off each side — you saw
10% of it.**

### Changed
- **A photograph now fills its card without cutting faces.** The whole picture is shown, and the
  space left around it is filled with a blurred, dimmed copy of the same picture rather than a black
  bar — the treatment a presentation system uses for a slide that does not match the screen. ⭐ A
  little cropping is still allowed, because a picture that never crops at all sits too small: the
  limit is that **no photograph loses more than 29% of a side**. On the venue's own shots that takes
  a one-row board from 10% of each picture visible to 71%.
  ⭐ A picture already close to the card's shape never reaches that limit, so it fills the card
  exactly as it did before and no blur appears at all — the treatment only shows up where it earns
  its place. ⚠️ Video still fills and crops: a blurred filler means a second copy of the clip
  decoding on every card, which is a real cost on a television.
  ⚠️ **One row of twelve is still the hardest place for a photograph.** 71% is a great deal better
  than 10%, but a wide picture in a card one-fifth as wide as it is tall is a small strip whichever
  way it is drawn. The dock rule asks for one column per charging position, and the photographs want
  fewer, wider columns; those two cannot both win on one screen and this does not settle it.

### Added
- **The 2.0 application icon.** Six channel blocks, two of them lit — the board itself, rather than a
  microphone. It was chosen over five other directions for one reason: it is the only one that is
  still legible at 16 pixels as a single drawing, because six blocks of flat colour is the easiest
  thing a small grid can draw. Every size is cut from one definition at that exact pixel count
  rather than resized from a large one.
  ⭐ **Windows has an application icon for the first time.** The installer and the executable have
  always shipped the packaging tool's default, because nothing was ever pointed at a file.
  ⚠️ The icon on light backgrounds — a browser tab — uses its own set of colours. The board's
  greens and ambers are tuned for a near-black screen and wash out to nothing on white.


## [2.0.0-beta.9] - 2026-10-17

The first build shaped by looking at the venue board itself rather than at photographs of it, and it
is a short one: three Planning Center failures that survived three releases turned out to be **one
line**, and the dock editor no longer lets a number through that can break the wall.

⛔⛔ **Every Planning Center failure since beta.6 was the same fault.** The worked example sent the
plan picker's raw value — `__next__`, the sentinel meaning *next upcoming* — as a plan id. Planning
Center said, with some justice, *"You must pass a plan id"*. And because an explicit plan id means
the server looks up no service type, it then swept **every** service type over three endpoints each:
83 requests, a message reading *"no service type set"* on a board that plainly has one, and
eventually a **429**. The 400, the contradiction and the rate limiting were never three bugs.

⚠️ **And opening the Planning Center panel could silently lose your service type.** The control was
given its stored value before the list of service types had loaded, which does nothing at all — so
it sat on *All service types* while the configuration said otherwise, and the next save threw the
setting away. Measured on a real board: the config held `1788894`, the control held nothing.

⭐ Both were found in minutes with remote access to the board, from the log viewer restored in
beta.7 and the message that names the failing request. Three releases of inference; three reads.

### Added
- **Pick the charger rather than measure it.** A dock row now offers a model — *Shure SBC200 — 2
  bays, 1 position, 3.9in*, and three more — and choosing one fills in the width, the number of
  places, and whether it can be asked what is in it. ⚠️ Both figures stay editable: they are derived
  from published outside widths rather than from a bay-layout drawing, so a tape measure wins.
  ⭐ **Other** is a first-class choice; a shelf is a place a microphone lives and has no model number.
  ⛔ Models whose dimensions could not be established are absent rather than guessed.

### Changed
- **A typed position width cannot exceed 12 inches** — and when it does, the message names the
  likely slip rather than only refusing: *"A position cannot be 39in… Did you mean 3.9in?"* A venue
  board was configured with exactly that typo. The column floor is the widest position underneath,
  so every column had to be 39 inches on a 55-inch screen: one column, and a wall that paged through
  twelve channels one at a time. The chain was working perfectly; nothing questioned the number it
  was given. ⚠️ One bad row no longer takes the good ones with it, and the server refuses the value
  too, because a number that breaks the board must not survive a save made from anywhere.

### Fixed
- **The worked example asks about a real plan** (the `__next__` fault above). "Next upcoming" now
  sends no plan at all, so the server resolves it when it matters — which is also why a panel left
  open for a week does not check last Sunday's plan.
- **The service type survives opening the panel.** It is restored from the configuration after the
  service list has loaded, rather than read back off an empty control. ⭐ Clearing it stays possible
  on purpose: *All service types* is a real answer.


## [2.0.0-beta.8] - 2026-10-17

One line, and it is the line the beta.7 test sheet opens on.

⛔⛔ beta.7 made the dock reach the **board**. It did not make it reach the **gear** — the note
under the screen picker took the same `docks = []` default and was called without them, so it said
*"Green Room Screen: 55in, nothing underneath it"* about a screen with a dock described. That note
is the one place an operator looks to confirm the chain is working, and it denied it.

⭐ It now reads *"a 3.9in position (Green Room run) is 156px here, so the board will not go
narrower"* — naming the dock, which is the point.

⚠️ Two call sites, two defaults, one missing argument each. `docks = []` reads as "no docks
described", which is a real state, so neither looked wrong. Both are guarded now.

### Fixed
- **The gear names the dock instead of denying it.** Found while writing the beta.7 field test:
  the first instruction was *describe a screen, describe the dock under it, check the gear says
  so* — and on beta.7 the gear would have said no. The test would have failed for the wrong
  reason, on the one chain that has never worked.

## [2.0.0-beta.7] - 2026-10-17

The first build answering a venue test, and the first on which **the dock can reach the board at
all**.

⛔⛔ Everything that made a column line up with the microphone under it was wired, tested and
correct, and was handed an empty list every time: `tv-layout.js` called for the screen's minimum
column width and never passed the docks. That is the whole of why *"describe a screen, describe the
dock under it, watch the column count follow"* has been the headline test for three releases and has
never once worked. One omitted argument.

⭐ **So that sentence is the thing to try first, again — and this is the first build where it can
possibly do anything.** A screen can now name **several** docks, because the Green Room has eleven
SBC200s under one television and the picker took one; and where every dock underneath says how many
places it has, **the places set the column count**: eight channels under eleven places draw eleven
columns rather than eight that point at nothing.

⚠️ Twelve changes, and none of them has run on a television either. The rendered board cannot be
drawn in a development browser on demo data — which is exactly why the broken argument above went
unnoticed for three releases.

### Added
- **A screen can have several docks underneath** (#252). It named exactly one, and the field test
  reported that as the plain limit it is: *"I can only choose 1 dock under a screen right now;
  however, I have 11 under the Green Room Screen I am testing and using in production now."* The
  row says back what the board will read off it — *2 docks underneath: 14 places, columns at least
  3.9in* — so the count can be checked against the table before it drives anything. ⛔ The number of
  positions on a dock had been typed, stored and read by nothing since it was added.
- **The dock's places set the column count** (#255). ⛔ `board-layout.mjs` has said *"the column
  count is the dock's, not the channel count's"* since #201 and it was never true — the dock only
  ever *capped*, by width. Your Columns-on-screen setting still wins, and so does physics: eleven
  places on a screen that fits eight of them is eight, because the other three cannot be pointed at.
  ⚠️ Only where every dock under the screen declares its positions, so no board already in use moves.
- **Channels can be put into a group again** (#243). ⛔ Nothing anywhere could do it: the board's
  drag editor was the only writer of a group's membership and lost its only way in when the menu bar
  was retired, so a group could be created, named, reordered and given a dwell time and would always
  be empty. There is a channel picker in the Groups section now, and each row says which *other*
  groups already hold that channel.
- **Groups and Screens & docks report themselves on the rail** (#250, #251). Groups sat blank while
  every neighbour said what was in it; it now reads *2 groups, 6 channels in none* — the count, plus
  the thing nothing else on the board tells you, since a channel in no group is invisible to anyone
  not on the combined view. ⚠️ Screens & docks was blank on **every** board out of the box: no
  shipped configuration carries a screens key, and the line insisted on one.

### Changed
- **Colour on a card means state; a figure wears ink** (#249). The frequency was painted with the
  token `.CRITICAL` uses and the offset with `.GOOD`'s, a few hundred pixels from the band those
  colours speak for — so a channel in perfect health showed a red number and a channel in trouble a
  green one. Reported from the venue as *"why is the frequency red"*, and the honest answer was that
  it had always been red and meant nothing by it.
- **The board declares that it is dark** (#253). A `<select>`'s popup, a spinner and a scrollbar are
  drawn by the browser, not by the stylesheet, and nothing said which way to draw them — so they
  rendered light while the controls around them were dark and handed down pale text. Reported while
  adding a receiver: *"the text is hard to read because of Dark Mode on my system."* ⏳ Windows High
  Contrast is a separate thing and is **not** addressed.
- **A Planning Center sync no longer reads as a broken one** (#217). The roster is found by trying
  several paths, and every miss was logged as a warning — measured against this account, **86
  requests of which 84 miss**, so a sync that worked perfectly wrote 84 alarming lines into the log
  somebody reads when something is wrong. The attempts are detail now and the *outcome* is one line,
  which tells apart the three cases that looked identical: found on a later path, nobody scheduled
  yet, or a token that cannot see the service type.
- **One Save button, one sentence that speaks for both lists** (#254). The screens and the docks are
  saved together on purpose — a screen names the dock beneath it, and two saves leave a window where
  it points at something that does not exist yet — but only the screens were ever summarised. So a
  dock with no name was dropped, correctly, and the line underneath talked about screens: *"I had to
  give the Dock a name before it would save."* It now says *1 screen saved. 1 dock incomplete — the
  row is still here to finish*, and names which list.

### Fixed
- **Logs showed nothing at all** (#244). `/api/logs` answered 200 with a JSON content type and an
  empty body, so the viewer failed with *"Unexpected end of JSON input"*. The handler's body had
  been deleted along with the Google Drive support that had been defined, unhelpfully, inside it.
  ⚠️ Valid Python, so it compiled and the whole suite passed.
- **A Planning Center failure named the request that failed** (#245). The fallback sweep makes some
  eighty requests and the reported status belonged to whichever ran *last* — so *"Planning Center
  returned 400"* pointed at a service type nobody had asked about. With #217 and #244, a failure
  here is now diagnosable from the log alone.
- **"Receivers — 0 found" on a board monitoring twelve channels** (#245). The line counted the
  discovery scan and nothing else, so an empty scan read as *you have no receivers* beside a wall of
  live meters. It counts the receivers the board actually talks to, by address — a four-channel box
  being one receiver.
- **The display mode survives a reload** (#248). Choosing a mode stored it and never cleared the old
  one from the URL, and the URL wins — so a board set to Pocket or Rack came back as Board. ⭐ Board
  twice was the tell: Rack is the default, so nothing was falling back.
- **A dock a screen names is read whichever way it was saved** (#252, #255). The single-dock field is
  still read and never written, so a board described under the older shape keeps its floor rather
  than silently widening its columns past the dock they were measured against.


## [2.0.0-beta.6] - 2026-10-16

Everything behind the gear. The menu bar is gone, the configuration page with it, and every surface
they reached is a section of one **Administration** page — including the ones that were still
micboard-era a tap away. The board itself gained its missing mode: **Rack**, **Board** and
**Pocket** are all built. A device opens as **Rack** and the operator picks the other two; nothing
switches mode on its own.

⛔ **This is the build to test on hardware.** Twenty-three changes, and **not one of them has run on
a television.** beta.5's own headline fault — every Screens & docks save returning 500 — is fixed
here, and that is the chain to exercise first, because it has never worked on a board: describe a
screen, describe the dock under it, and watch the column count follow.

⚠️ Four other things in here have never met the thing they are for: **Rack** and **Pocket** have only
been seen in a dev browser on demo data, the **Planning Center** panes have never talked to a real
account, and **saving a slot name** has never been seen to work at a venue — which this release also
fixes a probable cause of.

### Added
- **Pocket, the third mode** (#233). A phone, one hand, standing up: the channel that needs somebody
  is at the top, then everything else in slot order under a divider. ⛔ Nothing is filtered — the
  list never lies about how many channels there are. The Mode control is now **Rack · Board ·
  Pocket**, and the operator picks; there is no width threshold and nothing automatic.
- **Desk mode is now Rack, the FOH strip** (#233). It was the wall card stretched to full width, and
  at that shape the band, the name and the status chip overlapped. Each channel is now one row:
  device id, status, person, runtime, AF and RF as percentages each with a small trend beside the
  number, then frequency, offset and battery. ⛔ No photographs — a face is how the room identifies
  somebody, not how the operator does. **This is what a board shows by default**, so it is what a new
  installation looked like.
- **Slots is a table, and the board is never borrowed.** Naming people used to render every channel
  as a card with two boxes in it, which meant switching the group to all channels, turning the
  backgrounds off and forcing a television into desk mode — a trip that had to be patched twice
  because it never switched back. The table is a section like any other: one row per slot, the
  person typed, and the wall keeps showing the service while somebody types.
- **The slot stores the position a plan schedules somebody under** (#238). Planning Center writes
  both halves of a plan row — "Bob Roberts — Vocal 1" — and the board kept only the person, reading
  the position on every sync to decide *which* slot somebody belonged to and then discarding it. A
  sync overwrites it; typing fills the gaps. ⛔ It is not drawn on the card.
- **Planning Center is five sections, each owning its own settings** (#179). Connecting is done once
  ever and was four of twenty-six controls, yet it opened the panel; everything done repeatedly sat
  below it, down a scroll, behind a fold labelled "rarely changes". Connection, Matching, Rule sets,
  Calendar & automation and Live options now each save themselves. ⛔ Nothing below Connection can
  be touched before a connection exists — every list there is fetched from your account — and
  *Use Planning Center on this board* stays yours to switch on.
- **Matching ends in a worked example against a real plan** (#179). *11 of 12 slots would be filled.
  Vocal 1 → Jane Smith (slots 1, 7, by position). Pat Speaker — no position set.* Setting a matching
  rule was guesswork until you could see the result; this turns it into checking one. Nothing is
  applied, and it says so every time.
- **The administration rail names the dock list.** The item is **Screens & docks**, and its state
  line counts what is underneath a screen — `3 screens, 1 dock`, or `3 screens described` when
  there is nothing below them. The dock list has existed since 2.0.0-beta.5 but had no route of its
  own: it was a section further down the devices pane, reachable only by already knowing it was
  there.

### Changed
- **Everything underneath a screen is a dock.** This replaces the charging-dock / pickup-pad split
  described under 2.0.0-beta.5 below, which named the *absence* of charging as a different kind of
  object. There is now one kind of thing with three kinds: `charging`, `networked` (a charging dock
  that can also be asked what is in it — nothing reads this yet) and `noncharging`.

  Docks described on beta.5 are carried forward with their meaning intact: a stored `dock` becomes
  `charging` and a stored `pad` becomes `noncharging`. Nothing in the layout branches on the kind,
  so no board's columns change.
- **Choices read as what they do, not what they are called** (#179). The three ways a person reaches
  a slot are named cards saying what each does *and when to pick it*; teams are chips rather than a
  scrolling list of checkboxes; and the switch that can take somebody off a slot now says that it
  removes a name **a person put there by hand**.
- **Every pane behind the rail is in the 2.0 look.** The Planning Center sections were moved in
  before they were restyled, so for a while they wore uppercase headings and old buttons inside the
  new frame.

### Removed
- **Google Drive backgrounds are gone** (#83). The feature never put a file on a board: nothing
  called the fetch, so a fully authorized account still showed nothing, and authorization could not
  even start in the desktop app. Its settings UI, its five API routes and its module are removed —
  1,573 lines. ⚠️ A `cloud` block already in a `config.json` is left alone rather than rewritten,
  and any token in the OS keyring is left for you to remove if you want it gone.
- **The group list no longer tells you to press a key.** Its empty state read "Open a group from the
  bar and press E" — a menu bar retired in this release and a keyboard removed in 1.16.

### Fixed
- **Saving a screen or a dock no longer returns 500** (#203, #212). A rename left a name behind that
  nothing defined, so every save of the Screens & docks pane failed — on the build that introduced
  the pane. ⛔ **The whole chain from a described screen to a column count has therefore never run on
  a board**, and it is the first thing to try on this one.
- **Paging shows what the board is showing** (#215). The pager walked one list while the screen drew
  another, so a page could skip a channel that was on the wall.
- **The slot-name editor gives the board back** (#216). It switched a television into desk mode to
  draw its boxes and never switched back, and the only way out reloaded the board — into desk mode
  again. The editor it belonged to is gone entirely in this release.
- **A board remembers Rack or Board, like every other view preference** (#216).
- **Saving a slot name raced the reload it scheduled.** The reload was *called* rather than passed,
  so it ran while the arguments were still being evaluated and the browser was free to cancel the
  save. ⚠️ This is the likeliest reason saving a name has never been seen to work at a venue.
- **A trend no longer spans the card.** It was `flex: 1 1 auto` — about 370px of a 420px card — and
  stretched, so the same signal drew a different shape at every card width. It is now a fixed 92px,
  unstretched, and sits *after* its number: label, value, then the line that glosses it.
- **Administration is full screen**, as the design drew it, replacing the centred overlay over a
  dimmed board. A 760px card had no room for two panes, so the section rail had to reflow into a
  grid and every destination replaced it; full screen restores the fixed rail with a content area
  beside it, and Help now opens *next to* the rail instead of hiding it.
- **The Administration door named five of its nine sections.** It now names all of them, derived
  from the section list so a new section cannot be left out.
- **A red "no route registered for: about" warning appeared under the rail on every open**, because
  Help is drawn in the page rather than opening an editor and so registers no route. It also told
  people to "use the Menu instead" — a bar retired in 2.0.0-beta.5.
- **Screens & docks, and Logs, open inside Administration** instead of handing over to the old
  configuration page (#222, the first two of six panes). The editors moved with their logic intact;
  only the frame and the controls changed. The configuration page's two-tab strip is gone with the
  Logs tab, and `#settings=logs` — a link that named that tab — now opens Administration on Logs.
- **The log viewer kept following the file after you stopped looking at it.** It polls while its
  section is open and stops when the section is left or the page is closed.
- **Backgrounds opens inside Administration** too (#222, three of six panes). `#background=true`,
  which named a view of its own, now opens Administration on Backgrounds.
- **Receivers and Groups open inside Administration, and the configuration page is gone** (#222).
  Discovery, the discovered-device list and the channel-to-slot table are one **Receivers** section;
  the group list is its own **Groups** section. Nothing micboard-era is left behind the gear.
- **The recovery banner moved onto Administration.** It lived on the configuration page, which
  nothing opens any more — and it is the only way back from a configuration that will not load.
- **`This group` folded into `Groups`.** Two rail items both about groups could not be told apart
  from their labels; the group a screen is showing is a row in the list.

## [2.0.0-beta.5] - 2026-10-14

The answer to the beta.4 photographs. Fifteen changes, almost all of them to the card and the rules
that decide its size — and the first build where **Side by side means what it says**.

⛔ **This is the build to put on the wall.** Everything below was measured on a development board with
the television's geometry injected, because the browser available during development cannot run the
real layout pass. The faults these fix were found on the wall; the fixes have not been there.

### Added
- **A third place for the status colour: Edge rail.** The colour moves off the name band and onto a
  stripe down the card's leading edge, so the band shrinks to the text it holds and the photograph
  takes the height back. On a wall that is the whole trade — a bigger face for the same card. *Band
  only* and *Whole card* are unchanged and still there.

- **The board pages through channels it cannot show at once, and says why.** When a layout cannot fit
  every channel, the board shows what fits and brings the rest round on a timer rather than wrapping
  into a shape nobody asked for. A bar at the foot says which page it is on, how many channels there
  are in total, and how long until it moves — and it holds on a page when a channel there needs
  attention rather than cycling past it.

  ⚠️ Your *Page through* switch is never rewritten. If the board must page, it does, and the view
  panel says *"On anyway — 48 channels, 12 fit. Showing all of them in 4 parts."* When the channel
  count drops back, your setting simply takes effect again.

- **Config → Screens gained a Dock section.** What is on the table below a screen is described once —
  a **charging dock** that charges what sits in it, or a **pickup pad** where microphones are left
  without charging — and each screen points at the one beneath it.

  ⭐ This is what decides how many columns a board shows. A column points at a position on the table,
  so it may never be narrower than one. Measure the width of a single position: the SBC200 is 3.9in.

  ⛔ A board already describing a screen keeps working and keeps its column width; the Dock picker
  shows *"4.5in — from before, add a dock to replace it"* until you describe the dock itself.

### Changed
- **Side by side is always one row.** It used to become a grid as soon as there were more channels
  than columns — twelve channels on *Max 6* quietly became two rows of six. It now stays one row and
  pages the rest, because a column points at a dock position and there is no second row of dock for a
  second row of cards to point at. The cards are twice as tall for it.

  ⚠️ If you use *Side by side* with a fixed card shape (16:9 or 3:4), the board is a strip by
  construction — one row of 16:9 cards can only be so tall. Use *Auto* for one row, or *Fit* / *Grid*
  for a shaped card.

- **The card no longer drops anything to fit.** It used to hide the device name below 190px and the
  runtime digits below 120px. Width was never the right question: a 155px card in a one-row board has
  a thousand pixels of height. Narrow cards now restack what they carry instead of shedding it, and
  nothing on the card is ever hidden by width again.

- **The info drawer is two sparklines instead of a chart.** Audio and RF each get a trend line with
  their current value beside it, over one row of figures. Nobody read a value off the old streaming
  plot — the question is *"is it steady?"* — and the drawer now takes a third of the height it did,
  which the photograph gets back.

- **The device name is printed once.** It appeared both as the column heading and inside the name
  band. The band's copy is gone and the runtime takes its place, which is also what the 1.15.0 layout
  said would happen and never did.

- **Demo mode shows the system as it is.** It was missing every receiver type added since the fork,
  labelled every channel a handheld, and left the receiver heading reading *Slot N* on every card —
  which looks exactly like a real fault that is open on the issue tracker.

### Fixed
- **The screens editor no longer deletes the row you are filling in.** Saving replaced the form with
  the server's answer, which cannot contain an incomplete row — so the row being typed vanished, in
  the same breath as being told it had not been saved. ⭐ This is why no screen was ever successfully
  described, and therefore why the column minimum never took effect at all.

- **A fixed card shape no longer leaves the board a strip, and no longer runs off the bottom.** Twelve
  16:9 cards side by side filled 8% of a 1080p screen; twelve 3:4 cards needed 1692px of it and cut
  the last row off. The column count now gives way to the shape, and rows that do not fit become
  pages rather than disappearing below the fold.

- **The frequency reads MHz.** It said `Hz`, wrong by six orders of magnitude, on every card in every
  photograph taken of the wall.

- **The Help panel is readable.** It was translucent, so the board showed through the text — on the
  one screen somebody reads when they do not yet know how the board works. Its link was also too
  faint against the panel to meet contrast.

- **The card fills its own width in desk mode**, rather than leaving a gap down one side, and the
  name box no longer overlaps the drawer beneath it.

- **Switching from TV to Desk no longer collapses the board to a single column.** The TV layout left
  its column template behind, and desk mode could not use it.

- **`/data.json` names its own failures.** The board's payload was built as one expression, so any
  part of it failing took the whole endpoint down with no indication of which part — a board asking
  for its channels got nothing at all. Each piece is now built separately and logged by name, one bad
  receiver no longer hides every other receiver, and the device list is copied before it is read so a
  configuration save cannot quietly serve a board fewer receivers than it has.

### Known
- ⏳ **Nothing in this release has run on a television.** That is what it is for.
- ⏳ **The 500 on `/data.json` seen on the beta.4 board is not diagnosed.** The leading explanation —
  a configuration save colliding with a poll — was tested and ruled out. If it happens again, the log
  will now name the section that failed, which should be enough to finish it.
- ⏳ **Grid still shrinks its cards without limit.** Past about 48 channels the photograph is squeezed
  out entirely and the board becomes a coloured list. Deliberately left alone: it stays legible, and
  *Side by side* — the arrangement the wall runs — is unaffected.

## [2.0.0-beta.4] - 2026-10-13
Columns that line up with the microphones underneath them.

### Added
- **Wirelessboard can be told how big the screen is, so a column is never narrower than the
  microphone it points at.** The board on the wall sits above the charging dock, and a column is
  meant to correspond to a dock position — narrower than that and it stops pointing at anything.

  **Configuration → Screens** is where you describe each display: its name, the diagonal size it was
  sold as, and the width of one dock position. Leave the dock width empty for a screen with nothing
  underneath it, such as a laptop; it will have no minimum. Each board then picks which screen it is,
  once, from its own view settings — one choice, no typing, which matters on a television.

  ⚠️ The resolution is not asked for. Every screen reports its own, so a figure typed by hand could
  only ever describe a screen the board might not be on.

  ⛔ **Nothing changes until a screen is described and chosen.** A board that has not been measured
  behaves exactly as it did before, which is the behaviour every existing installation keeps.

  ⭐ Worth knowing why this is per screen rather than one setting: the same 4.5in dock position needs
  180 pixels on a 55in display and 231 on a 43in one, because the smaller screen is denser. One
  number could not have served two rooms.

### Known
- ⏳ **Two faults from the beta.2 photographs are still open.** *Fit* with a fixed card shape can
  still ask for more height than the screen has, which puts channels out of sight; and a very narrow
  card may still lose its name — though describing the screen should now prevent cards getting that
  narrow in the first place.
- ⏳ **Photographs want a portrait crop.** Unchanged: a card fills its space with the middle of the
  picture, so a wide stage photograph on a short card crops to the dark part of a stage.
  **Card shape → 3:4** in the view panel, or crop the photos.

## [2.0.0-beta.3] - 2026-10-12
The card layout on a real television, and a way for a beta board to hear about the next one.

The first build shaped by a board actually on a wall rather than a development machine. Photographs
of beta.2 running on a 1080p television turned up four faults; this fixes the one underneath most of
them, and adds the update channel that lets a board like that be told about builds like this.

### Fixed
- **Text no longer lands on top of other text on the card.** On a television the frequency readout
  was painted across the person's name — `Christian Nuckels150 Hz` instead of the name and
  `528.850 Hz` side by side. The spacing inside a card was being worked out from the card's
  *height* alone, so a tall narrow card reserved as much room for the meters and chart as a card
  filling the whole screen, and that space came out of the name. It now follows the width as well,
  which is what the text sizing already did. ⚠️ Nothing changes at the densities that were already
  correct — only the ones that were not.

### Added
- **Wirelessboard can follow the beta channel.** A new **Include Beta Releases** item in the tray
  menu, beside the automatic-check setting.

  ⛔ **Off on a normal installation**, so a board running a service is never offered a build that
  has not been through one.

  ⭐ **On for a board that is itself running a beta** — because until now such a board could not
  be told about anything at all. The ordinary release check cannot see a pre-release, so a board on
  2.0.0-beta.2 was told the newest version was 1.16.2, which is older than what it was running: no
  next beta, and no 2.0.0 either. Ticking or unticking it is always respected, so a tester can leave
  the channel and be offered the next ordinary release instead.

  When the update on offer is a pre-release, the update window says so, and says it has not been
  through a service.

### Known
- ⏳ **Three faults from the same photographs are still open.** A fixed card shape at a high column
  count still shrinks the board to a strip; *Fit* with a fixed shape still asks for more height than
  the screen has, which puts channels out of sight; and a very narrow card may still lose its name.
  The first is a question of warning you rather than a miscalculation, and the other two are
  expected to look different now the spacing is right — worth another photograph before either is
  changed.
- ⏳ **Photographs want a portrait crop.** Unchanged from beta.2: a card fills its space with the
  middle of the picture, so a wide stage photograph on a short card crops to the dark part of a
  stage. **Card shape → 3:4** in the view panel, or crop the photos.

## [2.0.0-beta.2] - 2026-10-12
Background photos actually load. Install this one rather than beta.1.

⛔ **beta.1 could not display a single background photo.** If you installed it and the cards came
up blank, that was this — not your folder, not your filenames, and not something you did. Nothing
else in beta.1 was affected.

### Fixed
- **Background photos load from the folder you configured.** They never did. The board resolved each
  file against the backgrounds folder correctly, and then checked it against the *working directory*
  instead before deciding whether it was allowed to serve it — so every photo outside that directory
  was refused. The default backgrounds folder is never inside it, which means the photo wall could
  not show a picture out of the box on any platform, and had not been able to since 1.12.0. It went
  unnoticed because nothing had ever put a photo onto a card through this code.

  ⚠️ The check itself is kept, pointed at the right folder. It is what stops a crafted address
  reaching files outside the backgrounds directory, and removing it would have fixed the photos and
  opened that door in the same change.

### Changed
- **The README and the configuration guide describe the board as it is now.** Both still explained a
  board driven by about twenty keyboard shortcuts, which 2.0 removed — so the instructions did
  nothing. The worst of it told anyone who had hidden the top bar that the keyboard was the way back
  in, which is both wrong and precisely the moment somebody needs a right answer. Every one of those
  now names the menu item or the control that does the job.
- **There is a screenshot of the actual 2.0 board**, with real photographs, showing the card as it
  looks: the picture uncovered, the status colour on the band, and the battery and time remaining
  beside the name.

### Known
- ⏳ **Photographs want a portrait crop.** A card fills its space with the middle of the picture, so
  a wide stage photograph on a short card crops to whatever is in the centre — often the dark part
  of a stage rather than a face. Set **Card shape → 3:4** in the view panel, or crop the photos
  themselves. This is not new in this release.

## [2.0.0-beta.1] - 2026-10-12
The 2.0 redesign, for testing before it goes anywhere near a service.

This is a **beta**. It is the first build of a substantial rework: the card has been rebuilt around
the photograph, the keyboard shortcuts have been retired in favour of controls you can tap, and the
Planning Center panel has been pulled apart into the three jobs it was doing at once. Please try it
on a board that is *not* running a service.

⛔ **Nothing in this release has been used on real hardware or during a real service.** Every part of
it has been tested and rendered on a development machine, which is not the same thing. The parts
most worth exercising first, because a surprise there would hurt most: switching between groups,
automatic re-sync writing to the configuration on its own, and the Planning Center Live timer.

⛔ **Existing boards will not be offered this update.** It is published as a pre-release, which the
in-app update check deliberately ignores. Install it by hand on a board you are happy to break.

### ⛔ The keyboard shortcuts are gone
**Every keyboard shortcut except `Escape` has been removed.** The board was operated with about
twenty single-key shortcuts, which worked well at a desk and not at all on the tablets and phones
this runs on — the screens with no keyboard were exactly the ones that could reach nothing. Every
one of them is now a control you can tap:

- The **gear in the bottom corner** opens a View panel holding everything about *this screen*:
  display mode, which group is showing, arrangement, columns, card shape, status colour, text size,
  backgrounds, the service-position strip, paging, fullscreen, the status stripe, the battery and
  chart drawer, the top bar, and the display-only lock.
- The **Menu** holds everything that changes *every board*: slot names, group editing,
  configuration, the background library, Planning Center, the scannable URL and demo mode.
- `Escape` still returns to the board, because getting out of a full-screen pane is not a shortcut.

The `?` shortcuts overlay has gone with them, and the Quick Start card now points at the gear.

⚠️ If you had muscle memory for `T`, `O`, `G` or any of the others, it will not work any more. This
is the change most likely to feel wrong, and the one most worth telling us about.

### Added
- **The board now says which settings are yours and which are everybody's.** The View panel says its
  settings change this device only; the configuration page says its changes reach every connected
  board, and shows how many are connected. If anyone else is watching, saving the configuration asks
  first and says what it will cost — "this will reload 2 other boards and briefly disconnect the
  receivers" — because a save tears down and rebuilds every receiver connection, which is a real
  interruption during a service. With nobody else connected you are never asked.
- **A screen can be locked to display only.** For a tablet screwed to a wall, or a phone handed to a
  volunteer so they can watch battery levels: the lock hides the editors, the configuration page,
  the background library and Planning Center on that device, and refuses demo mode. View settings
  still work, because none of them leave that browser. ⚠️ It is a guard against accidents, not a
  security control — the same switch turns it off, and the server has no password of any kind.
- **The board can page through its groups on a timer.** When there are more channels than fit, the
  wall cycles through the groups rather than shrinking every card. A board whose channels all fit
  never pages. Each group can be given its own time on screen, and a group can be left out of the
  rotation entirely.
- **Every channel now shows time remaining, even when the receiver will not say.** Where a receiver
  reports only a battery level, the board works the remaining time out from how fast that level is
  falling. ⛔ An estimate is always marked as one, with a `~` and a dotted underline — an estimate
  shown as a measurement is worse than no estimate at all. When there is not enough to go on, the
  board says nothing rather than guessing.
- **The configuration page now shows your groups, and what is in none of them.** A Groups panel
  lists every group with its channels and a count, and — the part the board's own editor could never
  answer — a row for channels in no group at all. Those are invisible to anyone viewing a group
  rather than the whole board, and until now nothing told you. It also flags a group pointing at a
  slot that no longer exists.
- **You can cap how many columns the board uses.** Twelve channels on a wide screen gives slivers
  about 155 pixels wide; capping at six makes each card twice that and puts the rest on a second
  row. It is a ceiling rather than an exact number, and nothing is ever hidden — channels that do
  not fit wrap onto another row.
- **Adding receivers now adds all their channels.** "Add all discovered devices" used to add one
  channel per receiver, so a four-channel receiver appeared as one row and the other three had to be
  typed in by hand. Discovered receivers now bring their channels with them, and the configuration
  page groups the rows by receiver so a rack is readable as a rack.
- **Photos can be chosen per person instead of only matched by filename.** The background library
  now lets you pick the file for a channel directly. Filename matching still works exactly as before
  and remains the default; this is for the cases where it cannot — two people with the same name, or
  a photo nobody wants to rename.
- **Slots can be cleared from the Planning Center panel.** Taking somebody off a slot used to mean a
  trip to the configuration page to empty one field and save everything. There is now a "clear this
  slot" choice per channel and a "clear all assignments" button that says how many it will affect
  and asks first. Slot IDs are kept, so next week's plan still matches.

### Added — Planning Center
- **Connecting is its own action, and it checks before it stores.** Enter the token and secret and
  press Connect: it authenticates against Planning Center first and only then saves to the system
  keyring. Setting up used to be save, fetch, discover it was wrong, save again — with a bad token
  stored in the meantime looking like a good one. ⛔ Connecting does not switch the integration on;
  that stays your decision and a save is what changes it.
- **The plan list opens on the next upcoming service, and names it.** "Next upcoming — Oct 12",
  rather than an empty dropdown you had to go looking in every week. ⛔ Syncing on "next" resolves
  the plan at the moment you sync, so a board left running for a week does not sync last Sunday.
- **Preview is now a list of what will change on your board.** It used to show what the plan
  contained — position, person, team. It now shows one row per slot: who is on it now, who would be
  after, and why. Contested slots come first, slots already correct are folded away, and a board
  that needs no changes says so outright instead of reporting "0 updates".
- **Rule sets, for different kinds of service.** Sunday morning, Wednesday youth and a Christmas Eve
  service rarely want the same matching rules. A rule set can be bound to a service type or a
  calendar folder and applies itself; anything it does not override is inherited, so a rule set that
  only wants a different team filter says only that.
- **The board can tell you when the plan has changed in Planning Center.** A plan edited an hour
  before a service is normal, and the board otherwise goes on showing the names it synced. A bar
  across the bottom says the names may be out of date and how long ago it checked. Watching is
  opt-in and stops once the service is over.
- **And it can re-sync by itself, if you ask it to.** Off by default and settable per rule set, so
  youth can be automatic while the main service stays manual. ⛔ When it runs it says what it did,
  including what it took *off* the board — the half you cannot undo by syncing again. A slot two
  people both claim is never guessed at.
- **An optional strip showing where the service has got to.** The current item, a timer, and what is
  next, in Planning Center's own three timer modes — full item length, end item on time, end service
  on time. Past zero the timer turns over and counts up, exactly as Live does. ⚠️ Live is often not
  running, and the strip says so plainly rather than showing a stale position as though it were
  current. Each screen chooses where to put it, including an unused card space on the wall.

### Changed
- **The card has been rebuilt so the photo is never covered by text.** The name, position and
  battery runtime sit in a band along the bottom of the card, and the band carries the channel's
  status colour. Above it the photograph is left completely alone — no dimming, no tint, nothing
  printed over a face.
- **Each card says which handheld or bodypack it is.** The heading above every card carries the
  equipment's own name — HH-1, BP-9 — and nothing else, so somebody walking up to the rack can see
  what to pick up. Receivers are usually labelled with both the equipment and a person ("HH-1
  Dave"), and the board was printing that whole label as a heading *and* showing the person on the
  card, so the same name appeared twice.
- **A channel that needs attention says so in words.** A small badge reads "Replace", "Low" or "RX
  error" next to its symbol, rather than relying on colour alone — which never worked for anyone who
  has trouble telling red from amber, and works even less well over a photograph. Healthy channels
  stay unmarked.
- **The time remaining has a battery beside it.** Filled to the level the receiver reports. On a
  channel where nothing has reported a level the icon stays an empty outline — which reads as "no
  information", not as a flat battery.
- **Narrow cards drop what they have no room for.** At twelve across, a card keeps the face, the
  name and the time remaining and leaves the position out, instead of wrapping "Teaching" into
  fragments down the side. You choose how many channels to see; the card works out what fits.
- **The arrangements are named for what they do.** "One row" is now "Side by side" and "one column"
  is "Stacked", each with a small picture of the result, because the old names described the grid
  rather than what you see. Nothing stored changes, so saved boards and shared links carry on
  working.
- **The Planning Center panel is in three parts instead of one long form.** Connect, then This week
  — the plan, Preview and Sync — and everything rarely touched folded away under Setup. The weekly
  job no longer inherits the setup job's friction, and the preview appears beside the button that
  produces it rather than at the bottom of the page under a heading called "PCO API Log".
- **Two people scheduled on the same slot are flagged and skipped.** The board used to write
  whichever name it resolved last, which was right about half the time and looked exactly as
  confident as a name that was right. The slot is now left exactly as it was, and the panel names
  both claimants so somebody can decide before the service.
- **Controls in the View panel are big enough to tap.** They were 22 pixels tall in a panel whose
  entire reason for existing is screens with no keyboard.

### Fixed
- **Deleting a channel no longer moves other people's names onto other channels.** Slot numbers were
  renumbered from the top every time the configuration changed, while groups and assignments kept
  pointing at the old numbers — so removing one channel silently moved people and groups onto
  different slots, and it looked like it had worked. Slot numbers are now an identity: a row keeps
  its number, and a new row takes one past the highest. Deleted numbers leave gaps, which is
  correct.
- **Opening the configuration page before the board had loaded no longer wipes it.** It offered four
  empty rows, and saving those replaced every configured channel with nothing. It now waits, and
  says it is waiting.
- **Hiding the top bar no longer leaves a touchscreen with no way back.** A small gear appears in the
  bottom corner whenever the bar is hidden, and now opens the whole View panel.
- **A failed Planning Center check is no longer read as an all-clear.** A dead network used to look
  like "nothing has changed". It now says it could not ask, and any standing warning stays up.

## [1.16.2] - 2026-10-11
A way back out of a hidden top bar, and a round of updates.

Small release with one real fix in it. If you have ever pressed `H` on a tablet and found yourself
stuck, this is for you; everything else here is maintenance.

### Fixed
- **Hiding the top bar no longer leaves a touchscreen with no way back.** Pressing `H` hides the Wirelessboard bar, and the bar is the only thing on the board you can click — so on a tablet or phone, with no keyboard to press `H` again, there was nothing left to touch. Worse, the choice is remembered per device, so the board came back that way after a restart and the only fixes were editing the address bar or clearing the browser's stored data. A small button now appears in the bottom corner whenever the bar is hidden, and brings it straight back. It shows up only while the bar is hidden, so a board in normal use looks exactly as it did.

### Changed
- **Everything under the hood is up to date, including Electron.** Ten dependency updates landed together, taking the project from twenty open security advisories down to two — and the two that remain have no fix available anywhere, sit in a tool that only runs on the build machine, and are not part of the app you install. The desktop runtime moved to Electron 43.5.0, a patch-level step on the same version the venue has been running since 1.11.0.
- **Release builds no longer hoard disk space.** Each release left about 1.2 GB of intermediate build files on GitHub for ninety days, which had quietly grown to 44 GB. They now expire after three days. Nothing you download is affected — the installers live on the release page, which is storage of a different kind.

## [1.16.1] - 2026-09-13
Makes SLX-D usable from the configuration page.

1.16.0 added SLX-D and SLX-D+, but saving a board that used one broke the configuration. This is
that fix and nothing else — update if you have one of these receivers, or plan to.

### Fixed
- **Saving a board with an SLX-D or SLX-D+ slot no longer breaks the configuration.** In 1.16.0 the configuration page saved those slots without their IP address and channel, and Wirelessboard then could not read the file it had just written: the save failed, and the next start came up on defaults in recovery mode. Both halves are fixed — the page now keeps the address for these models, and a receiver slot with no address is skipped with a warning instead of stopping the whole configuration from loading. ⚠️ If you hit this on 1.16.0, open the configuration page after updating and re-enter the IP address for your SLX-D slots; nothing else was lost. A test now checks that every supported model keeps its address on save, so a future model cannot ship the same way.

## [1.16.0] - 2026-08-30
Two more receivers.

The first new hardware Wirelessboard has learned to talk to since it was forked. Everything else
here follows from that: being able to pick the new models, and being able to tell which model is
which in the list.

### Added
- **SLX-D and SLX-D+ receivers are now supported.** They speak the same control protocol as ULX-D on the same network port, so they slot in beside the receivers Wirelessboard already drives: channel name, battery bars, battery runtime, audio and RF meters, and frequency all appear as usual. Two things to know. ⚠️ **SLX-D blocks third-party control by default** — you have to allow it on the receiver under *Advanced Settings → Controller Access*, or Wirelessboard will connect and then sit there receiving nothing. And these models simply do not report antenna, channel quality, transmitter offset or power lock, so those parts of the info drawer stay empty for them — that is the receiver, not a missing feature. They also do not appear in network discovery yet; add them by IP address for now.

### Changed
- **The device type list now names the devices.** The Type dropdown on the configuration page used to show `axtd`, `p10t`, `uhfr` and so on, which told you nothing unless you already knew. It now reads "Axient Digital (AD4D / AD4Q)", "PSM 1000 (IEM)", "UHF-R" and the rest. Existing configurations are unaffected — only the label changed, not what is stored.

## [1.15.2] - 2026-08-30
The other half of what 1.15.1 fixed.

1.15.1 stopped Wirelessboard answering you from its own memory when you asked for a plan's people.
This stops the wrong answer getting into that memory in the first place.

### Fixed
- **A plan with nobody scheduled on it yet is no longer reported as deleted.** When Wirelessboard could not read a plan's people it searched every service type in the account before giving up, then judged the plan from whichever search happened to be tried last. A plan that simply has no one rostered ends that search the same way a deleted plan does, so a perfectly good plan could be written off as gone — and remembered that way for five minutes. It now asks Planning Center about the plan itself before saying it no longer exists, and if the plan is there you get a message that says so and suggests what to check, rather than being told to pick a different one.

## [1.15.1] - 2026-08-30
Planning Center: picking a new plan works without restarting.

### Fixed
- **Loading a new plan's people no longer needs Wirelessboard restarted.** When a plan lookup failed, Wirelessboard remembered that plan as gone for five minutes and answered every later request from memory without asking Planning Center again. That was meant to stop the board wasting requests on a plan that had rolled off the schedule, but it also answered *you*: pick the plan, press Load People, and you got "that plan no longer exists" however many times you pressed it, because nothing was being sent. Restarting cleared it, which is why it looked like a restart was required. Pressing Load People, or changing the plan, now always asks Planning Center — the shortcut is kept only for the board's own background checks.
- **Changing the plan now clears the previous plan's people.** The people table and the assignment list below it stayed on screen after you picked a different plan, so the old service's names sat there looking like the new plan had loaded. They are now cleared as soon as the plan changes, and the assignment panel says to press Load People.

## [1.15.0] - 2026-08-30
More card, less furniture.

Photographs from a board in use showed the text taking over half of every card, most of it not
actually text but spacing, and the picture squeezed into what was left. This is the answer to that:
the text is now well under half the height it was, the photo is back to filling the card, and the
bar across the top of the page can be got rid of entirely.

Nothing here was achieved by making anything smaller to read. The type is the same size it was; what
went was padding, a wasted line, and a strip of page furniture.

### Added
- **The Wirelessboard bar across the top of the page can be hidden.** Press <kbd>H</kbd> to hide or show it. The bar sits outside the board, so it takes the same strip of height whichever mode you are in, and hiding it gives that height back to the channels. Bear in mind the Menu button on that bar is the only way to reach the settings with a mouse — with the bar hidden, <kbd>S</kbd> opens the config view, <kbd>?</kbd> lists the shortcuts, and <kbd>H</kbd> brings the bar back. Remembered per machine and shareable as `topbar=hidden`.

### Changed
- **The channel text is much more compact.** On a typical board the three lines took over half the card's height — and most of that was not text. It was padding, gaps, and a stray paragraph margin the TV view never overrode, plus a channel label stretched into a bar the full width of the card to hold four characters. Nothing was made smaller to fix it.
- **The slot label and the position now share a row under the name**, one at each end, instead of each taking a line of its own. They are both short tags, so a line each was a line spent on a handful of characters. Between this and the spacing above, the text block is now well under half the height it was.
- **Moving the text to the top or bottom keeps the photo whole again.** 1.14.0 gave the text its own band and shrank the picture to sit beside it, which removed the overlap but cost about a third of every photo. The photo now fills the card again at every placement, and the shading that keeps the text readable is gathered at the text's own edge instead of dimming the whole picture — so with the text at the bottom, the top two-thirds of every photo is clear, undimmed and full size.

## [1.14.0] - 2026-08-30
Finishing what 1.13.0 started.

1.13.0 added a control for moving the channel text around the card, meant for boards with photos
behind the channels. It did not do the job: the photo covers the whole card, so moving the text only
changed which part of the picture it sat on. This gives the text somewhere to go that is not on top
of the photo, and makes it smaller and better proportioned while it is there.

If you are on 1.13.0 and pressing <kbd>P</kbd> did not seem to help, this is why.

### Added
- **The card text can be sized up or down.** Press <kbd>Z</kbd> in TV mode to cycle medium, small and large. It scales all three lines together, on top of the size the layout already works out from the card, so it is a way to trade text against picture: smaller text leaves more room for the photo. Medium is the default and is the size the board already used. Remembered per machine and shareable as `type=small`, like the other view controls.

### Changed
- **Moving the card text to the top or bottom now moves the photo out of its way.** In 1.13.0 the text moved but the picture did not, because the picture is the whole card — so the text simply landed on a different part of the same face. Top and bottom now give the text a band of its own and let the photo take the rest of the card, so the two do not overlap at all. Middle is unchanged: the photo still fills the card with the text over the centre of it, which is the right answer when you want the picture whole. On a channel with no photo, all three placements behave exactly as before.
- **The channel text is better proportioned.** The channel id (`HH01`) was set at very nearly the same size as the person's name and took about a third of the text's height, which with a photo behind it was a lot of picture covered for the least useful line. The name is now clearly the largest, the device line sits below it and the channel id is smaller again. On a typical board the text takes about a fifth less room than it did.

## [1.13.0] - 2026-08-29
One control, for boards that put photos on the channels.

1.12.0 made those photos far easier to get onto the board. This is the other half of the same
complaint: once a photo is up, the text sits across the middle of it, which is where the face
usually is.

### Added
- **The channel text can be moved to the top, middle or bottom of the card.** Press <kbd>P</kbd> in TV mode to cycle it. This is mostly for boards using background photos: a face is rarely in the middle of the frame, and until now the text sat across the middle of the card with no way to move it off the subject. The photo itself does not move — it fills the card whichever placement you choose. Middle is the default and is exactly what the board did before, so nothing changes until you press the key. Like the arrangement and card shape controls, the choice is remembered on the machine and can be put in a link (`text=top`).

## [1.12.0] - 2026-08-28
Backgrounds that were in the folder all along.

Everything here is about one question: which file the board goes looking for when it puts a photo or
a video behind a channel. It accepted a single spelling and a single format, and anything else sat
in the backgrounds folder being ignored — in the worst case a file the settings pane had itself told
you to create, listed as missing while it was plainly there.

### Added
- **PNG, WebP and `.jpeg` photos can now be used as channel backgrounds.** Until now a photo had to be a `.jpg` — a screenshot, a logo with a transparent background, or anything exported from a design tool had to be converted first. All four formats are treated alike, so a file simply works where it used to be ignored. If a channel has more than one, the order of preference is `.jpg`, `.jpeg`, `.png`, `.webp`, which means adding a new file can never displace a photo that is already showing.
- **`.mov` videos can be used as channel backgrounds**, so a clip recorded on a phone or a camera can go straight into the backgrounds folder. `.mp4` is still preferred where a channel has both, and is still the safer choice: what actually plays is the video format inside the file rather than the extension on it, and a `.mov` recorded by a recent iPhone in **High Efficiency** mode may show nothing at all. Re-exporting it as H.264 MP4 fixes that.

### Changed
- The background filename guide in **Settings → Background Library** now names the file it actually found for each channel, rather than always printing the name you would have to give a new one.

### Fixed
- **Photos and videos are now found whatever their capitalisation.** The board looks for media named after the person on the channel, and it matched that name case-insensitively — but then checked the background folder for the all-lowercase spelling only. So `Jane Smith.JPG` or `Jane Smith.jpg` sat in the folder unused, the channel showed no photo, and the filename guide in the settings pane reported the file as missing while it was plainly there. Any capitalisation now matches, including on the extension, and the guide lists the file as it is actually named on disk rather than telling you to rename one the board is already using.

## [1.11.3] - 2026-08-16
The last of the freezes.

### Fixed
- **Running a Planning Center sync no longer stops the board while it works.** A sync makes several requests to Planning Center, and until now the whole board waited for them — channel updates stopped arriving, the interface stopped responding, and everything resumed only once the sync finished. That is poor timing by definition, since a sync is usually run shortly before a service. The requests now happen alongside the rest of the board instead of in front of it. Applying the result still happens the moment it arrives, exactly as before, so nothing about what a sync does to your channel assignments has changed.

## [1.11.2] - 2026-08-16
One fix, for something 1.11.1 introduced.

### Fixed
- **Channel text no longer runs off the card when the board is set to one row or one column.** Those arrangements make the channels narrower to fit them all on a line, but the name, position and device text was still being sized against the height of the row — and on a single row that height is the whole screen. The result was text scaled for a full-height row rendered into a card a fraction as wide, with whatever did not fit simply cut off. Text is now sized against whichever of the two dimensions is actually the tighter, and a long name wraps rather than disappearing. Fit to page and balanced grid are unaffected: their channels are never narrowed, so nothing about them changes.

## [1.11.1] - 2026-08-15
A board left running through a service could stop responding. This is mostly
about that.

Two separate things were holding the server still. Planning Center lookups ran
on the same single thread that serves everything else, so while one was in
flight the board did nothing at all — and a plan that had rolled off the
schedule was the worst case, because every lookup waited for two requests to
fail before giving up. Separately, the address behind the QR code was being
resolved on a networking call that took five seconds on some networks, once a
minute, with the whole board waiting each time.

Neither is a new fault. Both were reported from a venue running 1.11.0, and the
logs from that board are what identified them.

Also here: the two TV layout controls added in 1.11.0 were confusing and could
not produce the arrangement they were asked for.

### Added
- **One row, and one column.** The `O` key now offers *fit to page*, *one row*, *one column* and *balanced grid*. Putting every channel on a single line was the request that prompted this and was not previously possible: both of the old options arranged the board near a square, so twelve channels came out three rows deep whichever was chosen. Note that one row and one column narrow the channels to make room — twelve on a typical screen come out around a third of their usual width — which is the trade that makes them work.

### Changed
- **The two TV layout controls no longer describe themselves the same way.** `O` and `A` both offered "fit to page, landscape, portrait", so they read as one control listed twice. `O` is now **Arrangement** — how the channels are laid out — and `A` is **Card shape** — auto, 16:9 or 3:4. Both are listed in the help overlay (`?`), and a layout remembered from 1.11.0 carries over rather than resetting.
- **The QR code address is resolved in the background.** It is worked out when the board starts and refreshed periodically, instead of on a request. Setting `local_url` in `config.json` still skips the lookup altogether and remains the better answer for a site that knows its own address.

### Fixed
- **Planning Center lookups no longer stop the board.** The people, teams, plans, services, notes and preview requests now run alongside the rest of the server instead of in front of it. Previously each one held everything else — including the live channel updates — for as long as it took, up to twenty seconds where a plan no longer existed and the request had to time out twice.
- **A plan that has rolled off the schedule is recognised.** It is remembered as gone for a few minutes rather than being asked for again on every refresh, and the message now says the plan no longer exists instead of reporting a generic failure. A request that merely timed out is still retried, because that may be temporary.
- **The board no longer pauses for five seconds every minute** on networks where the machine's own name is slow to resolve.

## [1.11.0] - 2026-08-09
Mostly the board itself, and one long-overdue piece of housekeeping underneath
it.

A channel now says which transmitter it is, which it never did — and stops
saying who is on it twice, which it did on every assigned slot. How the board
arranges itself is now the operator's choice rather than a consequence of how
many channels happen to be on. And the desktop app no longer insists on
checking for updates on its own schedule.

Underneath, the Electron runtime the desktop app is built on moves forward five
major versions, closing eighteen security advisories. That is the largest
change here even though none of it is visible.

### Added
- **The device name on every channel.** The card now reads device, then person, then position, top to bottom. The transmitter's own channel label was already being sent to the board and was only ever visible by opening the info drawer, so there was no way to see which physical unit a slot was on at a glance. A transmitter that has not reported in yet leaves the line blank rather than showing a placeholder.
- **A choice of board layout.** Two controls in TV mode, both listed in the help overlay: **O** cycles the shape of the grid and **A** cycles the shape of a channel card, each between fit-to-page, landscape and portrait. Until now a card's proportions were whatever fell out of fitting every channel onto one screen — twelve channels gave short wide cards, three gave tall ones, with no say in it. Choosing a card shape keeps it, and the board scrolls when the channels no longer fit. Both choices are remembered on the machine, so a display that loses power comes back the way it was left; a link that names a layout still overrides them.
- **A way to turn off automatic update checks.** The desktop app checked for a new release every six hours with no way to stop it, which suited nobody managing their own update windows, running offline, or on a restricted network. The tray menu now offers *Check for Updates Automatically*, alongside a *Check for Updates Now* that works whether or not it is switched on. Turning it off stops the periodic check and the prompt it raises; it does not stop you asking.

### Changed
- **Electron 38 to 43, closing 18 security advisories.** The desktop app's runtime was five major versions behind and its line had stopped receiving security fixes, so those advisories had no patch to take. None was realistically exploitable here — the board opens in the operator's own browser, and the desktop app shows almost no web content of its own — but the runtime is on a supported line again.
- **The desk view stacks the three lines.** It previously put the position on the left with the name floated to the right, which cannot express a three-line order. It is the default view, so this is the arrangement most people will notice.
- **The keyboard shortcut list is generated from the shortcuts themselves.** It was maintained by hand and had fallen behind: **T**, which switches between the desk and TV views, was missing from it, as was **D**.
- **Smaller frontend assets.** Source maps are no longer built into the released board, which roughly halves it.

### Fixed
- **Slot editing saves what you typed.** Pressing **N** to name slots has been quietly broken since the application was first imported: the editor never filled in the existing name, pasting a list of names did nothing, and saving sent nothing at all. A duplicate element sharing a name with the editor's input was intercepting all three.
- **Windows builds were shipping different code from macOS builds.** The step that modernises one of the board's dependencies for older browsers never ran when packaging on Windows, because of the way a file path was matched. Windows installers have therefore been shipping code that some browsers may not accept. Both platforms now build the same thing, and the build fails if the released assets ever drift from their source again.
- **The board reported the wrong version on a source checkout.** 1.10.0 shipped frontend assets still identifying themselves as 1.9.1. A version bump now rebuilds them.

## [1.10.0] - 2026-08-09
One thing the photo/video settings had always asked of an operator and should
not have: that they know, and type, an absolute path.

Setting the background folder meant transcribing something like
`C:\Users\you\Pictures\board` by hand, with nothing to confirm it existed until
Save answered. There is now a Browse button beside the field.

### Added
- **A Browse button for the background folder.** The photo/video section asked for a folder but only accepted a typed absolute path, which on Windows meant transcribing something like `C:\Users\you\Pictures\board` by hand. There is now a picker beside the field: it walks the folders on the machine running the board, starting from the folder already in use and offering home, the usual media folders, and the drives. Choosing a folder fills the field; Save Folder still applies it, so nothing is written until that is pressed. The board opens in the operator's own browser rather than an application window, where no folder dialog can produce a real path — so the list comes from the service, which is on the machine that holds the media. It reports folder names only, and reads nothing.

## [1.9.1] - 2026-08-06
A repair release, for a fault that was quietly wrong rather than visibly
broken: on every board where Planning Center had assigned people, the slots
were labelled with their microphones instead — and the photos followed the
microphones with them.

### Fixed
- **A slot's photo and video follow the person, not the transmitter.** Wherever Planning Center had assigned someone, the board went on showing the microphone's own channel label — so the artwork for a slot was looked up under the device, and a photo only appeared where a transmitter happened to be named after whoever was holding it. Two things caused it. The assigned name was only honoured when the configuration also held a snapshot of the device name taken at the time, which a Planning Center sync never writes; it is now honoured unless there is positive evidence it has gone stale, which is a transmitter that has since been renamed. And the filename guide in the photo/video section derived its names from the device while the board looked for the person, so the two contradicted each other — they now come from one place, and what the guide prints is what the board goes looking for. Related: a transmitter renamed while the board was running used to delete the assignment from `config.json` outright; it is now left alone and the mismatch is logged.

## [1.9.0] - 2026-08-06
Two things the interface should have been saying and wasn't.

When discovery finds no receivers it now reports which networks it actually
searched, instead of leaving an empty panel and no next step — which is the
question behind almost every "it can't find my units". And the configuration
pane has a Close button, which it has needed since the application was
imported: the handler was there all along, only the button was missing.

### Added
- **The Discovered Devices panel says what happened when it finds nothing.** It used to show blank space, which told an operator whose receivers were missing nothing at all — not which networks had been searched, not even whether a search had run yet. It now reports the networks actually scanned and that each address was probed on TCP port 2202, so a board looking at `192.168.1.0/24` while the receivers sit on `10.100.50.x` is obvious at a glance rather than a mystery. Where no network is configured to scan at all it says that instead, because that is a different problem with a different fix, and offers a button that takes you straight to the manual CIDR ranges field. On a macOS board it also mentions the Local Network permission, which blocks discovery silently — last, and as one possibility among others, since a mis-set range is at least as likely. (#51)

### Fixed
- **The configuration pane has a Close button.** Leaving it meant pressing Escape, which reloads the whole page, or picking another view from the Menu — while the Background Library and Planning Center panes have had their own Close all along. The button's handler was already written and waiting; only the button was missing, the same way both editors were reachable only from the keyboard until 1.6.1. (#44)

## [1.8.0] - 2026-08-06
Two changes to how Wirelessboard reaches you, rather than to what it does
once it is running.

Updating no longer means noticing a line of text in a menu and going to a
web browser to do it by hand — the application asks, and installs it for you
if you say yes. And a release is now a single release with everything in it,
which it had not been: every version until this one produced two of them,
with the installers split between them and neither carrying any notes.

Both are first exercised by this release itself.

### Added
- **Updates can be installed from the application.** Until now the only sign that a new version existed was a line of text inside the tray menu, which nobody sees unless they open it, and following it opened a browser to download and install by hand. A window now appears when an update is available and stays there until it is answered — *Download and Install* fetches it, stops the board, and hands over to the installer, which brings the board back up on the new version. Nothing downloads or installs on its own: this application runs during live services, and an update that helped itself to the moment could take a board down mid-service, so the decision stays where it was. What changed is that the offer is no longer buried. Saying *Not now* silences that particular version — the next release asks again — while the tray goes on reporting it, because declining a prompt is not the same as wanting to forget it exists. (#52)

### Changed
- **A release is now one release, with its notes already written.** Each platform's packaging job used to publish its own, so every version produced two draft releases with the installers split between them and both bodies empty — they had to be consolidated and written up by hand before anyone could download anything. The platforms now only build, and a single job assembles the release from what they produce, taking the notes from this changelog. It refuses to create a release whose update manifests name a file that is not in it, which is the fault that made the split dangerous rather than merely untidy. (#45)

## [1.7.0] - 2026-08-05
A release about the configuration file surviving.

One operator action — saving a discovery subnet — destroyed a `config.json`
and left the board unable to start at all. Not slow to respond: never up,
because the configuration is loaded before the web server is, so the process
ended before anything was listening and there was no interface left to repair
it from. This release fixes the way that happened, makes it survivable when
something else damages the file, and gives an admin a way back that does not
involve editing JSON on the machine.

It also removes a Planning Center token that had been readable in this public
repository since the import from micboard.

### Added
- **A way back from a damaged configuration.** A board that cannot use its `config.json` now starts anyway, so the interface is reachable — but starting is not fixing, and the board comes up with no devices and deliberately writes nothing back. The config view now says so, naming the file, and offers two ways out: *Restore last working configuration*, which puts back the last `config.json` that loaded cleanly from a copy taken on every clean load, and *Reset to defaults*, which writes the same bytes a fresh install starts from. Neither deletes anything — the file being replaced is kept beside it as `config.json.rejected`, because a config that merely failed to parse is often a one character fix for whoever reads it next. The restore is offered only when a backup actually exists, and validates it before committing, rather than trading one broken config for another and reporting success. The backup is taken byte-for-byte off the file rather than rebuilt from memory, and only after a clean load — a board restarting onto a damaged config must not overwrite the last good copy with the damaged one, which is precisely the restart during which it has to survive. (#48)
- **Tests for the slot save rules.** Every fault fixed in 1.6.1 that lost data silently — a group dropping slots that were off screen, a configuration row discarded for want of a device type — was found by hand in a browser, and nothing stopped it coming back. The decisions behind both now live in `js/slot-rules.mjs`, which reads no DOM and imports nothing, and are covered by 17 tests: 31 JavaScript tests in total, up from 14. The cases are the faults themselves, including the counter-case that a slot genuinely dragged out of a group must still be removed — without it the fix for the first fault would make removal impossible. (#43)

### Changed
- **The request log no longer buries the diagnostic log.** Tornado writes a line per HTTP request, a board polls `/data.json` every five seconds, and every reload re-fetches the static assets. In a captured day from a site that came to 22,626 of 22,651 lines — 99.9% of the file — so the handful of lines describing an actual fault were scattered among them, and rotation by size, which was already in place, only made it worse by discarding the older ones sooner. Tornado grades these by status, so `tornado.access` now logs at WARNING: every failed request is kept and only the successful ones are dropped. Set `logging.access_level` to `INFO` to get the full request log back. (#46)
- **Runtime configuration and OS metadata are no longer tracked in Git.** `.gitignore` had listed `config/config.json` since it was written, under the heading *Runtime configuration containing secrets* — but ignore rules do not apply to files Git already tracks, so the rule had never had any effect and the file had been in this public repository the whole time, carrying a live Planning Center personal access token. **That token has been revoked.** It remains readable in earlier commits, so removing the file does not un-leak it; revoking it is what mattered. The 1.6.1 changelog already claimed these files were untracked, which was not true at the time. It is now. (#47)

### Fixed
- **Saving the configuration could destroy `config.json`, and the board would then not start.** Reported as a save that returned an error three times and a server that stopped responding within sixty seconds of launching. Four faults in one chain. The Save button was bound afresh on every visit to the settings view, and it lives in the served markup, so it outlived the function that bound it — three visits meant three click listeners, and one click meant three concurrent saves. Applying a configuration was moved onto a worker thread in 1.6.1, which also removed the only thing that had been keeping two saves apart: each one sets the slots, writes the file, then clears the shared tree, so one clearing in between another's write and its assignment put an empty object into the operator's `config.json`. Loading then indexed the slots key without a guard, so the resulting file raised `KeyError` — and because the configuration is read before the web thread starts, that ended the process rather than the board. Saves are serialised now, the Save button binds once and is disabled while a save is in flight, a configuration with no slots is an empty board reported loudly rather than a refusal to start, and the configuration file is written to a temporary file and moved into place so a write that cannot complete leaves the previous one intact. (#46)
- **A configuration that failed to load could be overwritten with defaults on the next start.** Loading fills in defaults from four separate helpers, and two paths wrote the result straight back — a Planning Center migration marker and the first-run UUID — so a board coming up on a damaged file replaced the one copy of the operator's settings with an empty board, silently. Neither writes now when the file did not load cleanly. An explicit save from the interface still does, because that is the way back out. (#46, #48)

## [1.6.1] - 2026-08-04
A repair release. Two faults in here slowed down or froze every installation,
not just one machine, and several more were destructive in the configuration
editor — *Clear IDs* erased every receiver's address. The group editor turns
out never to have opened at all.

Most of this came from reading a log captured on a Mac that was behaving
badly, and from going through the configuration UI properly for the first
time since the application was imported from micboard.

### Added
- **The slot and group editors are reachable with a mouse.** Both could only ever be opened from the keyboard, with **n** and **e**. `app.js` has always carried click handlers for `go-extended` and `go-groupedit` — written in the same guarded style as the menu entries that do exist, and doing slightly more than the shortcuts do, closing the HUD and resetting the view — but neither id has ever appeared in the markup, so the handlers were dead and anyone on a touchscreen or without a keyboard was locked out of both editors. They are now **Edit Slot Names** and **Edit This Group** in the Menu. *Edit This Group* is shown only while a group is being viewed, since editing one is meaningless in the combined view.
- **The Hide inactive charts checkbox is back.** The setting was fully implemented on every side — the sidebar carried its *Hide inactive charts* label, `channelview.js` honoured `hide_charts` when drawing a group, and the group API persisted it — but the `<input type="checkbox" id="chartCheck">` itself was missing, leaving an empty Bootstrap addon where it belonged. The gap dates from the original import, and it was also what made `updateEditor` throw (see *Fixed*). Restoring the one input makes a per-group setting reachable that until now could only be changed by editing `config.json` by hand.
- **A Slot ID field on the configuration page.** `extended_id` is the position a slot answers to — `Vocal 1`, `Band 2` — and it is what PCO matches a plan's positions against, but the configuration editor had no field for it: IP, type, channel, device name and extended name, and nothing for the position. Until now it could only be set indirectly, by assigning a person in the slot editor with *Remember each person's position* enabled. It is now editable directly, beside the name it belongs with.

### Fixed
- **Saving the configuration froze the whole application until it finished.** Applying a configuration tears every receiver down, waits for the old connections to go, then reconnects — seconds of unavoidable waiting, and all of it ran on the event loop, so every other request queued behind it. Measured before: a save took 2.2 s and the worst concurrent `/data.json` also took 2.2 s, having waited out the entire save. After: the same save, and the worst concurrent request took 6 ms. On the machine that prompted this the save took **12 seconds**, and the board was frozen for all twelve. The waiting itself is deliberate and has been left alone — the old sockets are dropped rather than closed, so the pause is what lets them go away before the same receivers are dialled again, and removing it risks a save that leaves receivers unreachable.
- **No thread pool in the application could ever be used.** `main()` started its five worker threads and returned immediately. The threads are non-daemon so the process stayed up, but a main thread that *finishes* runs the handlers registered with `threading._register_atexit` — one of which belongs to `concurrent.futures`, and sets a module-global shutdown flag. From that moment every thread pool in the process refused work with *cannot schedule new futures after interpreter shutdown*. Nothing had asked for one before, so it had never shown. The main thread now waits on the web thread, which also means Ctrl-C is noticed: signals are delivered to the main thread, and there had not been one to deliver them to.
- **Every request waited on a hostname lookup, and on some networks that cost five seconds each.** `localURL`, which builds the address for the QR code, resolved this host's own name on every call — and it is called from `/data.json`, which every open board requests every five seconds. Where that name does not resolve the lookup does not fail fast; it spends the full resolver timeout, and because the handler is synchronous it spends it holding the IOLoop, so every other request queues behind it. On site this showed as a floor of just over 5000 ms on *every* `/data.json`, with the backlog climbing past 100 seconds. The address is still re-resolved periodically, which was the point of doing it per request, but a slow or failing lookup now costs that once a minute instead of once per request, and failures are cached too — a lookup that times out is the expensive case. A lookup over a second now logs a warning naming `local_url`, which skips it entirely. Covered by `py/tests/test_local_url_cache.py`.
- **A rejected Planning Center token reported only "Unable to fetch service types".** A 401 and an unreachable API produced the same message, so telling them apart meant reading the server log. The reason matters here because **PCO credentials are kept in the computer's own system keyring, not in `config.json`** — so a token entered on one machine does not carry across to another, and the second machine fails with a 401 while its configuration looks completely correct. The message now says so, and reports the status for other failures.
- **The group editor sidebar never appeared, and the slot editor never opened.** Three independent faults, all dating from the original import, stacked on top of one another.

  `updateEditor` set `.checked` on an element with id `chartCheck` that was not in the markup, and `renderGroup` calls `updateEditor` on *every* invocation — so it threw every time, after the board itself had drawn but before anything the caller meant to do next. Pressing **n** never opened the slot editor, and pressing **e** left the sidebar heading on its hard-coded placeholder *Group 4* instead of the group being edited.

  `groupEditToggle` then added the `sidebar-open` class to `document.getElementsByClassName('container-fluid')[0]`. The navbar carries that class too and comes first in document order, so the class landed on an element the sidebar is not inside — and the rule that reveals it, `.sidebar-open .sidebar-nav`, needs an ancestor. The sidebar stayed `display: none` no matter what. It is now addressed by id, as every other module already did.

  Both editors now open, and the sidebar renders.
- A second dead id, `go-groupedit`, was dereferenced unguarded in `infoToggle`, taking down every caller of it the same way. `app.js` already null-checks that id; the two remaining sites now do too.
- **Saving the configuration threw away rows that had no device type, and said it had saved.** A row still missing its type was skipped — deliberately, since there is nothing useful to write — but the save then reported success and reloaded the page, so the row simply vanished. Filling in a receiver's address and pressing Save before picking the type from the dropdown was enough to lose it, with a green *saved* message as the only feedback. The save now stops instead: nothing is written, the rows stay on screen with what was typed into them, and a message beneath the Save button names each unfinished row and its address — *Nothing was saved. Choose a device type for slot 4 (10.100.50.77), or clear the row to discard it.* Untouched blank rows from **Add Row** are still ignored, as before. The message sits with the Save button rather than with the discovery settings well above it, where a save result could easily be off screen.
- **Saving a group silently dropped any slot that was not on screen at that moment.** The saved slot list is read back off the board, and the board only draws slots that have a transmitter — so a slot whose transmitter had not arrived yet was absent from the reading and was written out of the group for good. Nothing indicated it: the slot's own entry in `slots` survived, so only its membership of the group disappeared, and it was not offered in the editor's spare-slots tray either, leaving nothing to notice or drag back. A slot that is missing only because it has no transmitter is now kept in place. One that was genuinely dragged out is still removed — to be dragged it had to be drawn, which means it has a transmitter, and that is exactly what separates *never shown* from *deliberately removed*.
- **The slot editor crashed when a transmitter and the configuration disagreed.** Each list can briefly hold a slot the other does not — a configured slot has no transmitter until the next data push builds one, and a transmitter can outlive its entry in the configuration — and both were indexed without a guard, so the gap threw and took the editor down with it. Each side is now skipped when its counterpart is missing, matching what `renderDisplayList` already did.
- **Clear IDs on the configuration page wiped every receiver's IP address.** The button was wired to `.cfg-ip`, so pressing the control labelled *Clear IDs* emptied the address column and disconnected every configured receiver — the field it was meant to clear, the slot's position, had no input on that page at all (see *Added*). It now clears the Slot ID and leaves the addresses untouched.
- **Saving the configuration could discard the positions PCO had seeded.** `config_mix` treated an absent `extended_id` as an instruction to drop it, so any save from a page that did not send the field erased the positions written by the assign-once workflow. An absent field now means *not editing this* and the stored value stands; only a field that is present and empty clears it, which is what the operator pressing *Clear IDs* actually means.
- **Discovery reported far more devices than exist.** Three separate routes let something that is not a usable receiver into the list. An active scan reported **any host that accepted a TCP connection on port 2202**, even one that answered nothing at all — the probe returned a device record regardless of what came back. A multicast announcement was added **unconditionally**, with an unrecognised DCID merely logged afterwards. And Shure gear that is not a receiver this build can drive was added as `unknown`: only 274 of the 942 bundled DCIDs resolve to a supported receiver, the rest being transmitters and other models. A device is now reported only when it answers in Shure's framed reply format *and* resolves to a type Wirelessboard can actually drive; everything rejected is logged with the reason. (#21)
- **Clear IDs and Clear Extended Names did nothing in the slot editor.** Both buttons carried the same `id` as the pair on the settings page, and because the settings page sits inside `#micboard` — where the slot editor's own controls are cloned — it came first in document order. `getElementById` returns the first match, so those handlers attached to the settings buttons instead: the slot editor's own buttons were inert, while the settings ones quietly gained a second handler every time the editor was opened. The cloned controls now have their own ids, and the clone is removed before being re-added so reopening the editor cannot put duplicate ids back into the document.
- The duplicate-slot guard when saving the configuration compared a slot number against an array of objects, so it never matched and did nothing.

## [1.6.0] - 2026-08-03
The menu bar stops being silent: it says whether the server is up, and whether a
newer version exists. Alongside that, the build stops shipping 327 MB of tooling
it never used, and the release pipeline moves to Node 22 — which is what finally
cleared a deprecation list open since October.

**Intel Macs:** 1.5.1 was the last release with an `x64` build. See *Removed*.

### Added
- **The menu bar tells you when a new version is released.** Wirelessboard now asks GitHub for the latest release half a minute after start and every six hours after that, and reports either *Up to date (1.5.1)* or *Update available: 1.6.0* — the latter opening the release page when clicked. It is **notify only**: nothing is downloaded or installed on its own, because this runs during live services and an update that restarts the app mid-service is worse than one that waits. The check uses `/releases/latest`, which excludes drafts, so a version that has been built but not yet published is never announced. A failed check is logged and otherwise ignored rather than interrupting anyone. (#27)
- **JavaScript tests.** `npm test` now runs the Python suite and a new `npm run test:js` covering main-process logic, using `node:test` from Node 22 — no test framework added, and CI runs it. This is why the update check lives in `electron/update-check.js` with its network call injected: the whole thing is exercisable without a network or a running application.
- **The menu bar says what the server is doing.** Starting the application showed nothing at all until, five seconds later, a browser window appeared. The tray now reports *Starting the server…*, then *Server running* or *Server failed to start*, in both the tooltip and as the first item of its menu, and **Launch Wirelessboard** / **Edit Configuration** stay disabled until the server actually answers. (#14)

### Fixed
- **Tray → Open log file opened a stale log on Windows and Linux, not the one the interface shows.** The Electron process located the service's directory with `app.getPath('appData')`, which is not where the service writes on two of three platforms — Windows puts it under `AppData\Local` while `appData` is `AppData\Roaming`, and Linux uses `~/.local/share` against `~/.config`. Finding nothing there, it fell through to whatever pre-rename `micboard` file happened to exist, which looked like current output but was months old. **Open Configuration Directory** was resolved the same way and could land somewhere unrelated. Both now mirror `os_config_path()` in `py/config.py`, verified against it on all three platforms. macOS was always correct, which is why this only ever appeared on Windows. (#14)
- The last-resort log fallback no longer opens a path that does not exist, or a stale `micboard`-era file. If nothing has been written yet it says so and names the directory it expected.
- **Startup no longer guesses.** The browser was opened on a flat five-second timer regardless of whether the server was up — too early on a slow start, an unnecessary wait on a fast one. It now opens when the server answers, and reports a failure if it never does.
- The tray URL honours `WIRELESSBOARD_PORT` / `MICBOARD_PORT`, which the service already respected. A port set only in `config.json` is still not picked up by the tray.

### Changed
- **Load People moved into the PCO People section.** It sat in the plan row two steps above the table it fills. It is now at the top of that section with a line saying what it does and why it is disabled. (#31)
- **The PCO People table shows Position.** A row is one assignment, not one person, so somebody holding two positions on the same team produced two rows identical in every visible column — `Christian Nuckels / Band` twice, which reads as a duplicate. Both rows were correct; the column that distinguished them was missing.

### Security
- **eslint 8 → 9, clearing the rest of the deprecation list.** eslint 8 is end of life and its `@humanwhocodes/config-array` and `@humanwhocodes/object-schema` internals are deprecated, but `eslint-config-airbnb-base` declares peer `eslint ^7 || ^8` and has not shipped since 2022, so this needed a config replacement rather than a version bump. `.eslintrc.cjs` becomes `eslint.config.mjs` on `eslint-config-airbnb-extended`, a maintained flat-config port of the same rules. Every documented deviation was carried across, and two rules the port made stricter than airbnb-base — `brace-style` and `max-statements-per-line` — were restored to airbnb's own settings, checked against that package's source. Lint output is unchanged: the same 15 files, the same 12 warnings, no errors. A clean install now warns about 2 deprecated packages, down from 7; both remaining are `glob@7`/`inflight` required upstream by `@electron/asar`. (#12)
- **`urllib3` 2.6.3 → 2.7.0**, the one dependency here that reaches users — it is pinned in `py/requirements.txt` and ships inside the bundled service. **This raises the minimum Python to 3.10**, since 2.7 dropped 3.9. CI already builds on 3.11 and `npm run setup:venv` prefers 3.12, so only a source checkout pinned to 3.9 is affected; the documented prerequisite has been corrected from 3.9+ to 3.10+.
- Build-time: `@babel/plugin-transform-modules-systemjs` 7.27.1 → 7.29.8, `immutable` 5.1.3 → 5.1.9.
- **CI moves to Node 22 and electron-builder to 26.15.3, clearing the `node-gyp` deprecations.** `@electron/rebuild` had been held at 3.6.1 by an `overrides` entry ever since 4.0.1 broke the build — 4.x requires Node ≥ 22.12 and every workflow job ran Node 20. That old release dragged in `node-gyp@9`, and with it `npmlog`, `gauge`, `are-we-there-yet` and `@npmcli/move-file`, all deprecated and unsupported. electron-builder 26.10+ depends on `@electron/rebuild` 4.x directly, so with the runners on Node 22 the override is unnecessary and has been removed rather than repointed. Build-time vulnerabilities drop from 31 to 10, with **no criticals** (was 3), and a clean install now warns about 5 deprecated packages instead of 7. Verified by packaging locally: the native rebuild step still completes. (#12)
- **Build-time dependency updates:** `postcss` 8.5.6 → 8.5.25, `fast-uri` 3.1.0 → 3.1.5, `shell-quote` → 1.9.0, `concurrently` → 9.2.4. None of these reach a user; the packaged application still contains no third-party JavaScript beyond the vendored `boolean` stub.
- **`urllib3` 2.6.1 → 2.6.3.** The only dependency update here that reaches users: it is pinned in `py/requirements.txt` and ships inside the bundled service.
- **The application no longer packages 327 MB of build tooling.** `app-builder-lib` — electron-builder's own library — was listed as a runtime dependency, and electron-builder packages runtime dependencies into the app. Nothing in the application imports it; `main.js` requires only `electron`, `path`, `child_process` and `fs`, so there were never any third-party runtime dependencies at all. Moving it to `devDependencies` takes the packaged dependency tree from 309 packages to 2, and the production vulnerability count from 22 (18 high, 1 critical) to zero. Verified by packaging locally: `app-builder-lib` no longer appears anywhere in `app.asar`.

### Removed
- **Intel macOS builds.** Releases are Apple Silicon only from here. **1.5.1 is the last release with an `x64` disk image**, and it keeps working — Intel users should download [1.5.1](https://github.com/willcgage/wirelessboard/releases/tag/v1.5.1) rather than the latest release. There is no in-app updater, so nothing will try to move an Intel install onto a build it cannot run.

  The Intel job cost 200 of the 313 billable minutes a release takes: macOS bills at 10× and the Intel runner took twice as long as arm64 for identical work, making one architecture 64% of every release. It could not be folded into the arm64 job, because the bundled PyInstaller service is built natively and is not universal — packaging both arches on one runner puts an arm64 service inside the Intel app. GitHub also removes the last x86_64 image in Aug 2027. See #30.

## [1.5.1] - 2026-08-02
### Fixed
- **Upgrading no longer leaves the browser running the previous version's JavaScript and stylesheet.** Tornado sends no `Cache-Control` for static files, so browsers applied heuristic freshness and reused `app.js` without asking whether it was still current. After upgrading to 1.5.0 the server rendered the new markup while the script and stylesheet came from the 1.4.8 cache, and reloading did not help because the browser never asked. That one stale file produced three separate symptoms: the Teams chooser rendered but stayed permanently empty, plan labels kept their old `Aug 2 — ` format, the Service Type selector did nothing, and the panel wore the pre-1.5.0 colours. `/static/*` is now served with `Cache-Control: no-cache`, which keeps the cached copy and revalidates it — an unchanged bundle still costs only a `304`.
- The head count beside each team (`— 9 people`) was `#616161`, measuring 3.39:1 against the panel and failing the 4.5:1 AA floor. The team chooser also had no colour of its own, so anything inside it without a class — the empty-state line, the saved-filter list — inherited Bootstrap's near-black at 1.36:1.

### Changed
- **Notes is its own step.** The Note Category field sat beside the team tick boxes under the heading *Pick the teams that need mics*, which is not what it does. It is now step 4, and *How positions match slots* becomes step 5, review 6 and assign 7. Notes are only consulted when a position does not name a slot on its own, and the step says so.
- The team chooser is taller and full width, so a typical plan's teams are all visible without scrolling.

## [1.5.0] - 2026-08-02
Planning Center mapping, largely rebuilt around one correction: a slot serves a
*position*, not a team. Found while running three teams — Vocal Team, Band and
Speakers & Hosts — through a single rack.

### Added
- **The PCO panel picks teams from the plan instead of asking you to type them.** The team filter was a free-text, comma-separated box matched case-insensitively as a substring, so a team was one `&`-versus-`and` away from silently matching nobody — and nothing on screen showed which teams existed or that a name had failed to match. Choosing a plan now lists its teams as tick boxes with a head count each, taken from a new `GET /api/pco/teams`. That endpoint deliberately ignores `mapping.team_name_filter`, because a filtered-out team still has to be listed for it to be re-addable.
- **Hand assignments now teach the slot, so the next plan matches on its own.** Applying an assignment only ever wrote the person's name, which is the one part that changes week to week — so a rack whose slots carry no position label stayed manual forever. The assignment step now offers *Remember each person's position on the slot*, which writes the Planning Center position (`Electric Guitar 1`, not `Joe Spring`) into that slot's `extended_id`, and a **Slot ID** column showing what each slot has learned. Verified against a real plan: three slots assigned by hand, and the next resolution matched all three `via position` with no conflicts. Slots that already have an ID are never overwritten, so labels set up by hand still win.
- **A Service Type selector.** The interface has always read `pco-service-type-id` when building its payload, but the control was never added to the page, so the plan list aggregated every service type in the account — dozens of unrelated plans on a mid-sized church account. Picking a service type now scopes the list.

### Changed
- The PCO panel is laid out as numbered steps — connect, choose the plan, pick the teams, then how positions match slots. Mapping options used to be configured above the plan chooser, so they were set before there was any real data to set them against.
- Plan labels no longer read `Aug 2 — ` when a plan has no title, or when scoping to a single service type drops the service name from the response.
- **`mapping.position_number_fallback` now defaults to off.** A slot serves a *position*, not a team, so a position only auto-matches a slot whose own label says so. The fallback keys on the trailing number alone, and position names are unique within a Planning Center team rather than across a plan — so with more than one team scheduled, `Vocal 1` (Vocal Team), `Guitar 1` (Band) and `Host 1` (Speakers and Hosts) all reduce to `1` and every one of them claims the same `Mic 1` slot, producing a three-way conflict and an arbitrary winner. Anything the exact-label passes cannot place is now left unmatched for the operator to assign by hand rather than guessed at. Labelling both the mic and the IEM channel with the position name still fills both from one position. The option remains available for single-team plans.

  Existing installations are corrected on first start, once. The panel wrote this key on every save with its checkbox defaulting to checked, so anything that ever saved PCO settings carries an explicit `true` that was never a decision, and a changed default could not reach it. That value is turned off and the correction recorded under a top-level `migrations` key, so turning it back on — correct for a single-team plan — survives every later restart. The change is written to `config.json` and noted in the log.

### Fixed
- **Somebody scheduled to more than one team no longer loses all but one of their assignments.** `/api/pco/people` collapsed rows by person, keeping whichever team came back first, so a vocalist also rostered under Band was reported as a Band member and their vocal position disappeared from the plan entirely — on a real Sunday plan the Vocal Team roster read `Vocal 2`–`Vocal 6` with no `Vocal 1`, and the person holding it could not be given a microphone at all. Filtering to that team dropped them completely, since their row claimed a different one. Rows are now keyed by person *and* team *and* position, and still collapse across service times so a slot is never written twice.

  The sync path was never affected — `_dedupe_people` already keyed on position — which meant the assignment table and a sync disagreed about who was scheduled. They now report the same 20 assignments on the plan this was found on.
- **Running from source no longer serves the previous JavaScript bundle after a rebuild.** Tornado caches each static file's content hash for the life of the process and never invalidates it, so a server started before `npm run build` kept answering `304 Not Modified` against the hash it captured at startup — and the browser went on running the old bundle through a hard reload and in a new tab, because the validator still matched. `curl` sends no validator, reads from disk and shows the new bytes, so the file, the build and the served response all looked correct while the page was stale. Source checkouts now hash per request, which keeps conditional requests working and simply makes them tell the truth: a current validator still gets a `304`, a stale one now gets a `200`. Packaged builds are unchanged and keep the cached hash, since their bundle cannot change while the app runs. Development only.

## [1.4.8] - 2026-08-02
### Fixed
- **Receivers can be discovered on macOS 15 and later.** Discovery listens for Shure announcements on multicast `239.255.254.253:8427` and probes receivers on TCP 2202. Recent macOS versions gate both behind the Local Network privacy permission, and the application never declared why it needed that access, so the request carried no explanation — and because Wirelessboard runs in the menu bar with no window, there was nothing on screen to associate the prompt with. Denied access produced no devices and no error. The application now declares its local network usage.
- **Saved Planning Center credentials no longer read as missing a moment later.** `/data.json`, and both `/api/config` responses, served the raw configuration tree. The stored PCO auth block contains only `credential_id`, `version`, `salt` and `token_digest` — it has no `has_credentials` flag, because that exists only in the sanitized view. The browser replaces its cached configuration from `/data.json` on every poll, so the flag the Sync button checks was wiped seconds after each save. Saving logged *"Credentials stored securely in system keyring"* and syncing still reported *"store credentials and save before syncing"*.

### Security
- The PCO credential salt and token digest are no longer published to every client polling `/data.json`. All configuration payloads now go through a sanitizer that reduces the PCO block to its public view.

## [1.4.6] - 2026-08-02
### Fixed
- **PCO credentials can be stored from a packaged build.** Credentials live in the operating system keyring, and keyring chooses its backend at runtime through entry points declared in its distribution metadata. PyInstaller does not carry that metadata into the bundle, so the packaged app fell back to `keyring.backends.fail`, whose write raises. Saving credentials therefore never succeeded outside a source checkout, and the interface reported *"Cannot sync with PCO: store credentials and save before syncing."* The bundle now includes keyring's metadata and every backend module.
- A missing keyring backend now names itself in the error and the log, instead of surfacing as a generic message with nothing recorded.
- **Configuration is never read from or written to a frozen bundle.** `config_file()` preferred `app_dir()`, which in a packaged build is `sys._MEIPASS` — a directory inside the application bundle. Any `config.json` there took precedence over the user's real configuration, and on macOS writing inside a signed, notarized bundle both fails and invalidates the signature. That branch now applies only to source checkouts.

## [1.4.5] - 2026-08-02
### Fixed
- The macOS app declared both `LSBackgroundOnly` and `LSUIElement`. The first says the process presents no interface at all; the second makes it a menu-bar agent that may show a tray icon and windows, which is what this app actually does. `LSBackgroundOnly` has been dropped. Reported as an immediate crash on an M4 running macOS Tahoe 26.5.

## [1.4.4] - 2026-07-27
### Fixed
- **macOS builds are signed and notarized.** 1.4.3 signed both apps correctly and then failed notarization with `HTTP status code: 401. Invalid credentials`, because the stored app-specific password was not the one Apple expected. The credentials are now verified against Apple with `notarytool` before being stored, rather than discovered to be wrong by a release.

## [1.4.3] - 2026-07-26
> Never released. Signing succeeded on both architectures; notarization was rejected with a 401. Use 1.4.4.

### Fixed
- **macOS signing works.** The certificate supplied to CI had been exported by OpenSSL 3, which defaults to AES-256 with a SHA-256 MAC. Apple's Security framework reads only the legacy PKCS#12 encoding and rejects anything else as `MAC verification failed during PKCS12 import (wrong password?)` — a misleading message, since the password was correct. Re-exported with `PBE-SHA1-3DES` and a SHA-1 MAC.
- The certificate diagnostic lists every identity rather than only valid ones. An isolated keychain has no search-list context to chain a leaf through Apple's intermediate to the root, so the previous check reported zero valid identities for a perfectly good certificate.

## [1.4.2] - 2026-07-26
> Never released. The Windows installer built, but both macOS jobs failed importing the signing certificate. Use 1.4.3.

### Fixed
- **macOS builds are now genuinely signed and notarized.** 1.4.1 shipped the configuration for this but not the result: the certificate available to CI held no valid `Developer ID Application` identity, so electron-builder logged a warning, skipped signing, and the job still reported success. The certificate has been reissued and the release workflow now prints the identities it finds before building, so a missing one fails loudly instead of silently.
- **The Windows installer is back.** 1.4.1 produced none. `CSC_LINK` and `CSC_KEY_PASSWORD` are electron-builder's generic signing variables rather than macOS-specific ones, so setting them for the whole job handed the Apple certificate to `signtool`, which rejected it. They are now scoped to macOS.

## [1.4.1] - 2026-07-26
> Never released. The macOS builds from this tag are unsigned despite the entries below, and no Windows installer was produced. Use 1.4.2.

### Added
- macOS builds are signed with a Developer ID Application certificate and notarized by Apple. Signing turns on when the Apple credentials are configured, so a fork without them still builds (unsigned) rather than failing.
- Hardened-runtime entitlements in `resources/`, covering the JIT and unsigned executable memory Electron needs and the library validation the bundled Python service requires.

### Changed
- The macOS installers are built on separate runners per architecture: Apple Silicon on `macos-latest`, Intel on `macos-15-intel`.
- CI installs with `npm ci` instead of `npm install`, so every build starts from exactly what `package-lock.json` specifies.
- Lint configuration moved from `.eslintrc.json` to `.eslintrc.cjs` so each deviation from `airbnb-base` records why it exists.

### Fixed
- **The Intel macOS app shipped an Apple Silicon Python service and could never have run.** The bundled service is built natively and is not universal, but both architectures were packaged on one Apple Silicon runner, so the x64 app received an arm64 binary.
- **macOS refused to open the app with "damaged and can't be opened".** Nothing in the release was signed, and that is the message macOS shows for an unsigned app carrying a quarantine flag. Users of 1.4.0 and earlier can clear it with `xattr -dr com.apple.quarantine "/Applications/Wirelessboard Server.app"`.
- `node_modules` was tracked in Git despite being listed in `.gitignore`. Every checkout carried 25,516 stale files, and installing over them left packages whose contents did not match their versions, which is why the CI lint step died on files missing from inside eslint.
- The release workflow failed after publishing: the Windows job looked for its output in `release/win`, which electron-builder never writes, and the verification step's `find | head` pipeline aborted under `bash -eo pipefail`.
- `js/demodata.js` assigned to the global `window.name` while collecting transmitter names, and compared display styles with `==` in `js/channelview.js`. Removed dead code and unused imports throughout `js/`.
- `docs/installation.md` said the macOS desktop app was discontinued. It now documents which disk image to download for which Mac.

## [1.4.0] - 2026-07-26
### Added
- PCO sync now identifies each scheduled person by their Planning Center **team position name** (for example `Vocal 1`), read from `PlanPerson.attributes.team_position_name`. This is where the mic name and number now live.
- A single position can resolve to several slots, so the person under `Vocal 1` fills both the mic channel and its matching IEM channel in one sync.
- New `mapping.strategy` values: `position_or_note` (the new default) and `position`. The previous behaviour remains available as `note_or_brackets`.
- New `mapping.position_number_fallback` option (on by default). Lets position `Vocal 1` match slots labelled `Mic 1` and `IEM 1`, with the slot's configured device type checked so an `IEM` label only matches a PSM1000 (`p10t`) slot.
- New `mapping.seed_extended_id` option (off by default). Writes the position name into slots that have no `extended_id` yet, so later syncs match exactly.
- New `POST /api/pco/preview` endpoint and a **Preview Sync** button in the Planning Center view. Both resolve the full mapping without writing to `config.json`, reporting which slots each position matched, which rule matched them, anyone who matched nothing, and any slot claimed by two people.
- Sync and preview responses now include `slots_matched`, `unmatched`, and `conflicts`, and each assignment reports `position`, `team`, and `matched_via`.
- Python test suite under `py/tests/` (`npm test`), covering label normalization, the three matching passes, the device-type check, assignment resolution and application, idempotency, device-name preservation, PCO payload flattening, dedupe, and conflict detection. CI runs it alongside the build.
- ESLint configuration and an `npm run lint` script, so the existing eslint dev dependencies are actually used.
- `config/config.json.example` as a sanitized configuration template.

### Changed
- The PCO sync result table now shows position, person, team, matched slots, and the matching rule, with separate lists for unmatched people and conflicting slots.
- `mapping.team_name_filter` is applied consistently as a case-insensitive substring match everywhere. It previously required an exact match during sync while the people list used a substring match.
- Label comparison ignores case, punctuation, spacing, and leading zeros, so `Vocal 1`, `vocal-01`, and `VOCAL_1` are treated as the same label.
- Plan selection and plan-people fetching are shared between sync and the notes preview instead of being duplicated.
- Matching rules moved into a dedicated `py/pco_mapping.py`, free of network and config side effects.
- `.gitignore` now covers webpack output, `config/config.json`, and nested `.DS_Store` files.

### Fixed
- Slot resolution stopped at the first matching slot, so a person assigned to both a mic and an IEM only ever had one of the two updated.
- Label parsing stripped spaces before locating the trailing number, so `Vocal 1 2` was read as the number `12` and could cross-match a slot labelled `Mic 12`.
- Two people resolving to the same slot silently overwrote each other. Conflicts are now logged and reported in the sync and preview responses.
- Socket, discovery, and Google Drive failures that were silently swallowed now log at debug level with a traceback. Behaviour is unchanged; the failures are simply diagnosable now.
- Bare `except:` clauses narrowed to `except Exception:` / `except OSError:`.
- `docs/api.md` no longer claims a `/micboard.json` endpoint exists; only `/data.json` is served.
- The Docker frontend stage installed with `--omit=dev` and then relied on the committed `node_modules` arriving via `COPY . .` to supply webpack. It now installs devDependencies properly and skips the postinstall virtualenv helper, and a `.dockerignore` keeps the host tree from overwriting the install.

### Removed
- `py/util.py`, whose only symbol `TVLookup()` was never imported.
- The dead `micboard_json()` wrapper, the two unused reload-config handler classes, and the unreachable second `return` in `localURL()`.
- Leftover debug `print` and `console.log` statements from request handlers and the frontend.
- `node_modules`, `config/config.json`, and `config/wirelessboard.log` are no longer tracked in Git. A fresh clone now requires `npm install`, and `config/config.json` is created at runtime from your own settings (see `config/config.json.example`).

## [1.3.4] - 2025-12-13
### Added
- PCO Note Category field now has a Fetch Notes preview button that shows the plan’s notes inline and lets you choose People vs Plan notes.

### Changed
- Demo PCO config form now displays explicit labels for all fields to improve accessibility and clarity.
- Switched IBM Plex imports to the compiled CSS to remove Sass @import deprecation warnings and rebuilt frontend bundles.

### Fixed
- PCO people loader now applies the Team Name Filter when fetching plan people.
- PCO sync results now show the note content read from the configured Note Category.
- TV mode backgrounds now add a dark scrim and label chips so overlay text stays readable on images and videos.
- PCO sync now preserves device/channel names and only updates extended IDs/labels, preventing PCO data from overwriting device naming.
- Google Drive OAuth flow now falls back to stored scopes and rejects unexpected credential types when completing authorization.
- Git ignores Python bytecode caches to keep working trees clean.
- Upgraded urllib3 to 2.6.1 to address compressed-response decompression DoS (CWE-409).

## [1.3.2] - 2025-11-12
### Added
- Background Library option to choose a default TV mode background (images or videos) and auto-enable it when TV mode activates.

### Changed
- _Nothing yet._

### Fixed
- _Nothing yet._

## [1.3.1] - 2025-11-08
### Fixed
- Wirelessboard Server tray icon now bundles the current rotating log files so the "Open log file" item matches the UI log viewer.

## [1.3.0] - 2025-11-08
### Added
- Google Drive background provider with OAuth flow, REST endpoints, and Config UI controls for uploading client secrets, managing tokens, and browsing shared media.

### Changed
- Minimum supported Python runtime is now 3.12; local virtualenv bootstrap prefers `python3.12`, and release bundles are built from the Homebrew 3.12 toolchain.
- Background Library card now groups local folders and cloud providers, preventing layout overlap with discovered devices and keeping background settings together.
- Top navigation now surfaces a consolidated Menu dropdown: Help opens the HUD overlay, and Background Library / Planning Center launch their own full-screen configuration views.

### Fixed
- PyInstaller distribution now embeds the Python 3.12 framework, restoring the packaged UI launch on macOS after adding Google API dependencies.
- Google Drive OAuth flow now reuses the scopes negotiated during authorization when reporting state back to the UI, preventing missing scope metadata after consent.
- Added an inline close control so the Config and PCO sections can be dismissed reliably on 4K televisions and other ultra-high-resolution displays.

## [1.2.5] - 2025-11-08

### Added
- Discovery controls now live alongside the Discovered Devices list in the Config view, with an inline alert that surfaces Shure Update Utility/DCID requirements.

### Changed
- Configuration API responses (`GET/POST /api/config`) and downstream UI now expose live discovery/DCID status so the browser reflects backend readiness without a reload.

## [1.2.0] - 2025-11-05
### Added
- Background Library picker inside the Config view so operators can choose or reset the background media folder without editing files.
- REST endpoint (`GET/POST /api/backgrounds`) powering the picker, returning the active path and persisting updates when no CLI override is present.
- PCO assignment table now surfaces inline warnings when slots are missing device or extended names, guiding operators to update Config before syncing people.

### Changed
- Background asset handler now resolves the folder dynamically, so updates made via the picker take effect immediately for `/bg/...` requests.
- Documentation refreshed to cover the in-app folder selector, command-line overrides, default per-platform paths, and the PCO credential workflow.

### Fixed
- Extended names on the channel faceplate now resize and align without overlapping the primary label.

## [1.1.0] - 2025-10-06
### Added
- Project-wide Python lockfile (`py/requirements.lock`) and `npm run pip:lock` helper to regenerate pinned dependencies alongside `py/requirements.txt`.
- Semantic versioning workflow powered by `npm version` and `scripts/sync-version.js`, keeping Python artefacts and release tags in sync.
- Dedicated versioning guide (`docs/versioning.md`) and CI check to ensure `package.json` and `py/version.py` remain aligned.
- Secure Planning Center credential store backed by the host keyring (`py/pco_credentials.py`) with automatic migration from plaintext tokens.
- PCO configuration API now returns a sanitized credential summary and the UI surfaces keyring status indicators without echoing secrets in the browser.
### Changed
- Saving the PCO configuration only persists metadata in `config.json`; credentials are migrated into the keyring on demand and verified via stored digests.
- Frontend PCO workflows hide token/secret inputs after save and require stored credentials before syncing assignments to prevent accidental plaintext reuse.
- `api/pco/config` responses reuse sanitized metadata for both initial loads and POST responses, keeping `micboard.config` free of sensitive values.
### Fixed
- Pinned the Electron runtime in development dependencies so `npm run release:mac` can build packages locally and in CI without missing-module failures.
- CI macOS builds now remove the temporary virtualenv after bundling so Electron Builder no longer encounters symlinks to system Python binaries.
- Eliminated npm install warnings by forcing published `@electron/rebuild` releases and vendoring a maintained `boolean` shim, removing git-based `node-gyp` and deprecated transitive packages.

## [1.0.4] - 2025-10-04
### Added
- Bundled-server build now auto-detects Python interpreters, allowing macOS releases to succeed even when `/usr/bin/python` shims are missing.
### Changed
- Ignored generated `dist/` and `release/` artefacts so local builds don't pollute git status.

## [1.0.3] - 2025-09-27
### Changed
- Documented that macOS and Windows release jobs publish directly to the tag's GitHub Release using the workflow token.
### Fixed
- Exported `GH_TOKEN` in the desktop packaging workflow so Electron Builder can upload artefacts during tagged builds.

## [1.0.2] - 2025-09-27
> Superseded by 1.0.3 before publication.

## [0.9.0] - 2025-09-27
### Added
- Planning Center Online (PCO) integration: backend endpoints (`GET/POST /api/pco/config`, `GET /api/pco/plans`, `GET /api/pco/people`, `POST /api/pco/sync`).
- Dedicated PCO settings page: enable/credentials, note category, team filter, global plan selector, people loader, assignment preview and apply.
- Config editor enhancements: discovered devices list, add-all-discovered, slot rendering from config, add/delete row controls, clear IDs/Names.
- Device name maintenance tools: API endpoints and Config buttons to clear slot names and re-fetch live device labels without disturbing extended names.
- URL-hash navigation for `settings=true` and `pco=true`, with back button handling to move between PCO and Config.
- Python virtualenv helpers: `setup:venv`, `postinstall` to auto-install Python deps; `npm run server` uses the project venv by default.

### Changed
- Frontend modernized to Bootstrap 5 with a responsive PCO UI and HUD overlay.
- Build pipeline updated to Webpack 5 with SCSS and IBM Plex fonts.
- Demo-mode HUD auto-opens only on initial load and no longer blocks Config/PCO.
- Unified single-view behavior: Micboard, Config, and PCO now toggle through a common visibility utility.
- Docker and Python versions updated; npm packages refreshed.
- Development watch task now ignores local config JSON so editing slots doesn't force a server restart loop.
- Documented recommended TV background image dimensions and background directory location for PSD templates.

### Fixed
- Duplicate IDs and stray tags in `demo.html` causing autofill and layout issues; removed duplicate templates and invalid tags.
- Config editor errors and typos: missing `renderSlotList`, misspelled `renderDiscoverdDeviceList`, undefined `dragSetup`; implemented correct functions and removed undefined calls.
- Config editor behaviors: hide/show IP/Channel for offline/empty types, delete-row wiring, clear-config workflows.
- Stale build artifacts causing runtime ReferenceErrors; ensured clean rebuild and consistent asset loading.
- PCO slot assignments now only update Extended Names; the Shure device name column continues to reflect the receiver label.
- Clearing extended or device names now persists correctly after saving, and UI buttons show feedback when actions run.

## [0.8.7-updates] - 2022-03-08

## [0.8.7] - 2021-05-28


## [0.8.5] - 2019-10-10
### Added
- Device configuration page.
- Estimated battery times for devices using Shure rechargeable batteries.
- Offline device type for devices like PSM900s.
- Added color guide to help HUD.
- Custom QR code support using `local_url` config key.
- docker-compose for simplified docker deployment.

### Changed
- Migrated CSS display from flex to grid based system.
- Cleaned up node dependencies.
- Updated DCID map with additional devices.

### Fixed
- Disable caching for background images.
- Updated Dockerfile to Node 10.
- Invalid 'p10t' device type in configuration documentation.
- Resolved issue with PyInstaller that required the Mac app to be occasionally restarted.
- Cleaned up device discovery code.


## [0.8.0] - 2019-8-29
Initial public beta

[0.8.5]: https://github.com/karlcswanson/micboard/compare/v0.8.0...v0.8.5
[0.8.0]: https://github.com/karlcswanson/micboard/releases/tag/v0.8.0
