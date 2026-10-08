# Public release checklist

## Supplement collection for the first experimental release

The initial gaps below are historical findings. Preparation for
`Proton-HEVC-11.0-2-r1` now includes official Wine Mono 11.2.0 and Gecko 2.47.4
source releases; the exact eSpeak fork commit recorded by CI; ONNX source and
notices matched through the official binary archive's hash and embedded commit;
fmt/spdlog sources; selected Rust lockfile dependencies; Xalia/SDL sources and
notices for all 12 byte-matched managed dependencies; and version-specific ICU
notices. These supplements accompany the original recursive CI source snapshot.

The phonemize build used a floating `pic.zip` URL, so its historical revision
cannot be proven from retained logs. Best-available source and its MIT notices
are provided with that limitation stated, not as a bit-for-bit reproducible
source reconstruction. The shipped tashkeel model was hash-matched to its
historical MIT-licensed source, with upstream notices.

This is an engineering source/notice delivery effort, not legal certification.
Preserve upstream licences and the detailed provenance/limitations in release
assets. Source archives must remain available alongside binaries; a bare link
to a moving branch is not their replacement. No game files or Steam credentials
are distributed. Original candidate labels describe the pre-supplement snapshot.

The CI source-build pipeline succeeds (run `33966305836`). Its binaries with
the corrected Windows-to-Linux Steam registration were user-confirmed working
with ZZZ Cloud and Genshin Cloud. The registration fix and client confirmations
are committed at `ee93d90`. Compilation is not the outstanding release gate.

## Initial source and notices review (before supplements)

A bounded inspection of the CI archives found the following. This is engineering
release-readiness evidence, not a legal certification or a complete dependency
audit. Do not label the source snapshot complete merely because it is large.

| Component | Included evidence | Remaining work |
|---|---|---|
| Modified Wine | Actual source, generated `build/src-wine`, patches, recursive dependencies and build commands | Preserve the matching snapshot durably; make runner-specific rebuild instructions usable elsewhere. |
| Wine Mono 11.2.0 / Gecko 2.47.4 | Prebuilt archives in `proton/contrib`; upstream references in distribution licence | Obtain/provide the matching source under applicable component terms; inspect bundled dependencies and notices. |
| Xalia 0.4.9 | Prebuilt archive, not complete source | Preserve required notices and record exact source provenance; do not assume its requirements equal Wine's. |
| Piper dependency chain | Runtime libraries for eSpeak NG 1.52.0.1, ONNX Runtime 1.14.1 and piper-phonemize 1.2.0 | Recover matching inputs, especially copyleft eSpeak NG source; add dependency notices. `proton/piper/CMakeLists.txt` fetches a moving `pic` branch for phonemize, so version labels alone are insufficient. |
| Cargo dependencies | Lockfiles and build configuration; crate cache is outside the snapshot | Inventory shipped crates and satisfy their individual licence/notice requirements. |
| ICU | Prebuilt libraries; `proton/icu/README.md` identifies release-68-2 | Preserve ICU's licence/notice. Permissive licensing does not automatically require a source bundle. |
| OpenVR | Source and BSD licence already present | Preserve notices; do not treat this as an absent-source blocker. |

Keep the original LICENSE, LICENSE.OFL and other vendor notices, and supplement
missing coverage. A draft/prerelease designation does not waive distribution
requirements. The corrected local `11.0-2-hevc.4-r1` archive keeps the original
compiled binaries and source snapshot, with a separate archive of the committed
packaging recipe. It was held locally pending the supplemental collection above.

This branch adds concrete supplemental materials for the accessible part of that
review:

- `packaging/THIRD-PARTY-NOTICES.md` gives a short component delivery table and
  precise remaining inputs for the inaccessible local candidate.
- `packaging/source-delivery-manifest.json` records exact upstream URLs/digests
  that were available without downloading large archives.
- `packaging/third-party-notices/` stores exact notice/license texts for Wine
  Mono, Wine Gecko, Xalia, Piper, piper-phonemize, eSpeak NG, ONNX Runtime, ICU
  and OpenVR, and both packagers include those files in
  `hevc-metadata/release-materials/`.

These files narrow the release-materials gap, but they do not certify complete
corresponding source. Wine Mono source is located but still needs durable release
delivery with the candidate; Gecko's exact 2.47.4 source delivery and Piper's
moving `piper-phonemize` `pic` snapshot still require the original
candidate/build inputs listed in `THIRD-PARTY-NOTICES.md`.

## ProtonPlus inclusion

Assuming “Proton hub” means ProtonPlus, its current contribution guide describes
definition-driven providers. After a distributable release is available:

1. Search existing requests and discuss adding Proton HEVC with the maintainers.
2. Add a provider in `src/models/providers/definitions/proton.vala` using the
   existing GitHub release source, with a stable ID and exact binary asset name.
3. Explicitly distinguish binary and source archives, and define install layout.
4. Add provider/registry/layout fixtures and run the documented tests.
5. Submit a PR against `main`. Inclusion is maintainer-reviewed, not automatic.

No published minimum release count or fixed waiting period was found in the
inspected guide. We have not submitted a provider request or PR.

References:
- https://github.com/Vysp3r/ProtonPlus/blob/main/CONTRIBUTING.md#adding-a-provider
- https://github.com/Vysp3r/ProtonPlus/blob/main/docs/provider-architecture.md
