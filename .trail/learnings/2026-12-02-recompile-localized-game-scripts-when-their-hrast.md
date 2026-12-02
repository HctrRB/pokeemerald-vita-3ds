---
title: Recompile localized game scripts when their included text changes
author: Hrast
date: 2026-12-02
branch: feature/i18n-fr-it-ptbr-integration
id: l-d81b141c
scope: repo
status: active
src: agent
touches:
  - CMakeLists.txt
  - NOTICE.md
  - build_all.ps1
  - build_all.sh
  - build_vita.sh
  - builder/pokeemerald_vita_builder/rom.py
  - builder/tests/test_web.py
  - docs/guides/ADDING_A_LANGUAGE.md
  - docs/guides/BUILD.md
  - docs/reference/WEB_BUILDER.md
---

## Decided
Declare the text includes as inputs of the assembler command because the preprocessor expands them before the assembler runs.
## Tried and ruled out
Updating a ROM text manifest alone can appear to work because the stage has the new bytes, while an incremental build reuses an older object.
## Watch out
Compare the compiled symbol with the cartridge data after changing localization. A successful build and an updated staging file do not prove the object was regenerated.
In the code: CMakeLists.txt tracks the Mystery Gift includes and the shared event-script includes as dependencies of their translation units.
