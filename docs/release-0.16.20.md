# 0.16.20 Remove the unused Skills tab

One interface cleanup on top of 0.16.19, for both the full app and Herms on Google Play.

## Change

- **Plugins and MCP.** Me > Skills & plugins is now Me > Plugins & MCP. The unused
  Skills tab is removed, Plugins opens first, and only Plugins and MCP remain.
- Skills remain available in the Hub and in scheduled-job settings. Installed Hub skills
  open their existing detail page directly with the selected profile. Requests without a
  profile keep their existing detail route and server behavior.

## Server plugin

Skill detail lookup now follows the Hub's selected profile. Requests without a profile keep
their existing behavior. Deploy the complete matching `server/mobile/` and restart through
the supported gateway control to enable this path.

## Herms on Google Play

The closed test is open: join https://groups.google.com/g/herms-testers, then open
https://play.google.com/apps/testing/dev.avifenesh.hermes.play and tap Become a tester.
Details and feedback: https://github.com/avifenesh/hermes-android-app/issues/41. The
sideload app on this page stays "Hermes" and can be installed next to it.

## Artifact

| Identity | Value |
|---|---|
| Package | `dev.avifenesh.hermes` |
| Version | `0.16.20` / versionCode `52` |
| APK | `Hermes-0.16.20.apk` |
| Bytes | `14886415` |
| APK SHA-256 | `13590051f3841c9e09a47eb1fcf1520f0e47f39d244207e76b83be98c67b578b` |
| Signer SHA-256 | `cdd83d31e6ea91a853a973ed8647cb3a6f5408d1301b2e1e6d06a04bd33a27ee` |

## Executed focused verification

- Full and Play JVM unit tests: 207 and 261 passed, zero failures or errors. Both
  release lint tasks passed. The signed full release APK built successfully.
- Skills catalog integration: 2 passed, including a skill that exists only in another
  profile; the default lookup stays separate and an unknown profile returns 404.
- The Extensions screen was inspected on an Android 15 emulator in Night and Day
  themes against an isolated synthetic gateway: only Plugins and MCP are visible,
  Plugins is selected, and no Skills tab remains.
- The exact delivered APK passed the distribution boundary guard, signer and
  package/version checks. It was freshly installed on the emulator, paired over HTTPS
  to the isolated synthetic review backend, opened a locally installed Hub skill directly,
  and completed a chat send and scripted reply.
- The plain-HTTP loopback pairing attempt was rejected by the release network security
  policy as expected; the successful release check used HTTPS without changing the app.

These are focused checks, not physical-phone QA or a new Play submission. Install the
complete matching `server/mobile/` and restart through the supported gateway control to
enable selected-profile skill details.
