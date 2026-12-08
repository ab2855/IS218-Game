# Current distraction images

Ashlee supplied these four pictures and requested replacing the previous horror set. Files are bundled unchanged; no external image requests are needed. They rotate in this order with the existing 1.2-second photo, zoom and shake behavior. Original sources/licenses were not supplied or independently verified.

| File | Picture | SHA-256 |
| --- | --- | --- |
| `campus-1.webp` | Canvas notification meme | `538fa1241080894f9846af365bd0ca237fe35bf4f4214014932b40bc78c6b73e` |
| `campus-2.webp` | Zero-point assignment screenshot | `fec5f6d08c6f26625fcb98c87a7fce9394300e4cda0ff11b89bcf1e7fc85c51f` |
| `campus-3.webp` | F — see me after class | `e2a0d2ed12f9fa18c3b2699d8f1b0ffffadbc40badfcf003f3bb0759dec78d6f` |
| `campus-4.webp` | Missed calls from Mom | `0a5f9a6900a1fe43199e5cf34996f44d7665b350bb68fad9263a0793d6527ff9` |

## Archived asset notes
The following notes describe earlier assets. The previous five horror images have been removed from the current build.

# Scare image sources

The five active jumpscare images were supplied by Ashlee in **PanicType Photos.zip**. They are bundled locally as `panictype/static/images/scare-1.webp` through `scare-5.webp`, preserving the supplied image bytes. They rotate on eligible mistakes. The display preserves each image’s aspect ratio with contain sizing. The old zoom was removed; the photo shakes for two seconds, followed by five more seconds of screen shake. Supplied image bytes are unchanged.

| Game file | Supplied ZIP filename | SHA-256 |
| --- | --- | --- |
| scare-1.webp | ChatGPT Image Dec 6, 2026, 09_01_05 PM.webp | 757f379cdbb6aefae5a87cac5a28cfd360f493b576fe22b868deb2585bcf708a |
| scare-2.webp | ChatGPT Image Dec 6, 2026, 09_01_23 PM.webp | c641458ba7f0b457ed7409faf947b78ec996b81d6bfd495401edd6e1f2bebc03 |
| scare-3.webp | ChatGPT Image Dec 6, 2026, 09_01_29 PM.webp | 38a4309db48b2ea8b4a6156cdad6f0e32316691dc72d98bba1a6354c44cb3902 |
| scare-4.webp | ChatGPT Image Dec 6, 2026, 09_01_34 PM.webp | 371b12f2045efea5585a61a2313ded7d801e48b7d4f1863174fb707e2b324639 |
| scare-5.webp | ChatGPT Image Dec 6, 2026, 09_01_39 PM.webp | 22d8b9762526c1919dc244ff96a786937f88f7d5ba84a5c8b5e8a35d3b83d9e5 |

Original creators, internet source URLs and license details were not supplied. ZIP filenames alone do not establish authorship or AI generation. No affiliation with a commercial horror franchise is claimed.

These replace the two earlier Unsplash mask photos. Their credits remain in Git history; the unused image files were removed from the current build. Images were inspected and matched to the supplied five-picture set. Earlier failed imports in the project record are historical; the ZIP import succeeded.


## Race music (December 7)
Ashlee supplied `xtremefreddy-game-music-loop-7-145285.mp3` in a ZIP. Bundled unchanged as `panictype/static/audio/race-music.mp3`. Original source/license was not included and has not been independently verified. It loops during active races at 25% volume, follows the Sound checkbox, and stops/resets at race end. Music is independent of the Shadow scares checkbox. The previously requested separate scream file has not been integrated.


## Jumpscare sound (December 7)
Ashlee supplied `universfield-male-death-scream-123078.mp3` in a ZIP; bundled unchanged as `panictype/static/audio/jump-scare.mp3`. Source/license documentation was not supplied or independently verified. Replaces the synthesized tone. Plays once per accepted scare, for at most the 2-second photo interval; Sound off, scares off, stop and race completion stop it immediately. Background music remains independent. No loop on the scream.


## Fifth photo and exclusive reaction sound
Ashlee supplied the fifth photo (`campus-5.webp`) and `freesound_community-aww-cute-reaction-6208.mp3` (`audio/photo-reaction.mp3`). Both are bundled unchanged. Only the fifth photo selects this clip; the other four select the existing scream. The photo interval ends playback, and Sound off / Stop / completion stop both clips. The reaction does not loop. Original source/license documentation was not supplied or independently verified.

Observed browser check: the first four images left the reaction paused; the fifth played the reaction while the scream remained paused. Turning Sound off stopped both. All 27 server tests passed. Added a deterministic browser routing/mute regression test; no new CI result is claimed here.
