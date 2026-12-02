---
title: Limit the localized move type phrase before adding battle punctuation
author: Hrast
date: 2026-12-02
branch: feature/i18n-fr-it-ptbr-integration
id: l-acd1dd02
scope: repo
status: active
src: agent
touches:
  - NOTICE.md
  - build_vita.sh
  - builder/pokeemerald_vita_builder/rom.py
  - docs/guides/ADDING_A_LANGUAGE.md
  - docs/guides/BUILD.md
  - docs/reference/WEB_BUILDER.md
  - tools/locales/localize.py
  - tools/vita_pak/build_web_payload.py
  - web/index.html
  - web/js/app.js
---

## Decided
Reserve room for the punctuation and terminator before copying the type-of-move phrase because the destination is smaller than the French and Italian retail phrases.
## Tried and ruled out
Increasing the table width alone fails because the copy into the fixed battle buffer remains unbounded.
## Watch out
A successful build cannot catch this because it does not exercise the battle message. The French and Italian ROMs have rows of up to 21 and 20 bytes before the terminator, respectively, and the battle buffer is 16 bytes.
In the code: the FR/IT staging patches guard the sATypeMove_Table copy into gBattleTextBuff2 before ChooseTypeOfMoveUsedString appends punctuation.
