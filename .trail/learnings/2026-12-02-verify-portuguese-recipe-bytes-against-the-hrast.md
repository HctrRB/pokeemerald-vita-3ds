---
title: Verify Portuguese recipe bytes against the published translation catalog
author: Hrast
date: 2026-12-02
branch: feature/i18n-fr-it-ptbr-integration
id: l-d989cdb6
scope: repo
status: active
src: agent
touches:
  - NOTICE.md
  - build_all.ps1
  - build_all.sh
  - build_vita.sh
  - builder/pokeemerald_vita_builder/rom.py
  - builder/tests/test_web.py
  - docs/guides/ADDING_A_LANGUAGE.md
  - docs/guides/BUILD.md
  - docs/reference/WEB_BUILDER.md
  - tools/locales/localize.py
---

## Decided
Attribute Brazilian Portuguese recipe literals to the published catalog because its translation is staged over the English cartridge. Count only complete verified runs from reconstructed script or game data when another cartridge happens to match.
## Tried and ruled out
Increasing the literal limit would admit unexplained bytes. Removing the path-wide checks would also hide game graphics and other data with no catalog provenance.
## Watch out
The raw scan still applies to the complete BPEE recipe, because the PT-BR build uses that cart. Keep mixed matches and all non-catalog assets under the existing audit rules.
In the code: gen_recipe.py --translation verifies catalog text and encodes short zero runs as explicit fills. release_audit.py --pt-br-stage reconstructs the localized bundles and reports complete catalog matches separately.
