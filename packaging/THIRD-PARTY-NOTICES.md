# Third-party notice index

This is a supplemental index, not a replacement for the original files. Keep
the upstream `LICENSE`, `LICENSE.OFL`, `COPYING.LIB`, and vendor notices in the
candidate. The component inventory in
[`release-components.csv`](release-components.csv) is the machine-readable
record; `pending` entries are deliberately not release approval.

| Component | Version | Evidence to retain | Current state |
|---|---|---|---|
| Modified Wine | pinned Wine commit | Wine source, five patches, original Wine notices | pending matching source delivery |
| Wine Mono / Gecko | 11.2.0 / 2.47.4 | exact prebuilt input notices and matching source where required | pending |
| Xalia | 0.4.9 | exact source provenance and its notices | pending; do not apply Wine assumptions automatically |
| Piper chain | eSpeak NG 1.52.0.1, ONNX Runtime 1.14.1, piper-phonemize 1.2.0 | version-specific inputs and notices, especially eSpeak NG source | pending |
| Cargo dependencies | locked versions | shipped crate inventory and each applicable notice | pending |
| ICU | release-68-2 | ICU notice in the original location and index | pending notice review |
| OpenVR | repository source and BSD license | preserve source and BSD notice | pending final archive association, not an absent-source blocker |

This index does not decide legal obligations. A permissive, notice-only
disposition is component-specific and still needs evidence. A missing matching
source must be recorded as a blocker; substituting a nearby version is not
evidence for the original binary.
