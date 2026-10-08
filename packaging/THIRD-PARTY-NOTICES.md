# First-release component notices and source delivery notes

This file supplements, and does not replace, upstream `LICENSE`,
`LICENSE.OFL`, `PATENTS.AV1`, `COPYING` and per-directory notices retained from
Proton and its dependencies. It records concrete materials added for the first
public binary-release candidate; it is not a legal certification or a complete
SBOM/audit framework.

Evidence was taken from the pinned Proton `proton-11.0-2` source at commit
`db9e6ffbf24a95b104fb699dd62532c70a2f9a51`, especially `Makefile.in`, `.gitmodules`
and `icu/README.md`, plus the upstream release/license files named below.
Final binary package paths are the installed `files/...` paths produced by the
packagers, not source-tree or `proton/dist` guesses.

| Component/version | Exact license evidence | Minimum delivery action selected for release | Supplied by this PR | Remaining evidence/input |
|---|---|---|---|---|
| Modified Wine: `dc26e61847081a1b5cb0733dc30feba6ee575482` plus HEVC patches | Wine LGPL text is retained from the built/source trees; this repo also packages `COPYING.LIB` and `LICENSE.md` for the local HEVC wrapper/patch metadata. | Durably publish the matching patched Wine/source snapshot, generated sources, patches and recipe for the exact binary candidate. | Packagers now include this file and `source-delivery-manifest.json` under `hevc-metadata/release-materials/`. | Need the actual `11.0-2-hevc.4-r1` candidate archive, source snapshot, recipe archive, manifest/checksums and provenance/logs to verify exact matching-source retention. |
| Wine Mono 11.2.0 | Upstream release `wine-mono-11.2.0` publishes `wine-mono-11.2.0-src.tar.xz` with digest `sha256:aebef9b43dca80b3ebe4a0ada0f45925d833f371ba5b42f5acf9990461568ba9`; upstream `COPYING` says bundled code includes GPL/LGPL/MIT/MS-PL/zlib pieces. Proton downloads `wine-mono-11.2.0-x86.tar.xz`. | Include the upstream source tarball with the release source materials and verify the shipped binary archive digest/contents against the candidate. | `third-party-notices/wine-mono-COPYING.txt`; exact source URL and digest recorded in `source-delivery-manifest.json`. | Need candidate binary/source archive listing or manifest to confirm the shipped Mono archive/installed tree. |
| Wine Gecko 2.47.4 | Pinned Proton downloads `wine-gecko-2.47.4-x86.tar.xz` and `wine-gecko-2.47.4-x86_64.tar.xz` from WineHQ. Proton `dist.LICENSE` identifies wine-gecko as MPL-2.0 and points to SourceForge source. | Include MPL-2.0 notice and make the exact 2.47.4 Covered Software source available by reasonable means before public release. | `third-party-notices/wine-gecko-MPL-2.0.txt`; binary URLs and remaining blocker are recorded in `source-delivery-manifest.json`. | Need exact upstream source archive/build recipe and candidate file hashes/listing. Do not substitute a nearby Gecko version. |
| Xalia 0.4.9 | `madewokherd/xalia` tag `xalia-0.4.9`, `LICENSE`: MIT, copyright 2022 Esme Povirk. Proton downloads `xalia-0.4.9-net48-mono.zip` with release digest `sha256:e2c94a40f68f63660cc06405a641bc4e5a2e9b9320b9608e01a21feb6f6709c5`. | Include the MIT notice and record source/release provenance; verify candidate contents. | `third-party-notices/xalia-LICENSE.txt` and manifest entry. | Need candidate listing/hash to confirm the exact shipped zip/tree. |
| Piper commit `9d06b74959570772e8bcbe7a3f696664d2421167` | `shaunren/piper` commit `9d06b...`, `LICENSE.md`: MIT, copyright 2022 Michael Hansen. | Include Piper notice; retain exact source and generated/external build inputs for shipped libraries/data. | `third-party-notices/piper-LICENSE.md`; source-candidate packaging now snapshots Piper `ExternalProject` source directories when present under `obj-piper-*`. | Pinned `CMakeLists.txt` fetches `shaunren/piper-phonemize` from moving branch `pic`; need original build directory/cache/logs to prove the exact historical commit. |
| piper-phonemize 1.2.0 | Observed current `shaunren/piper-phonemize` `pic` head is `5ecbb9b59abcffe03a9775ae82491c9ac5037f4d`, `LICENSE.md`: MIT, copyright 2023 Michael Hansen; bundled uni-algo notice offers public-domain dedication plus MIT fallback. | Include notices; retain the exact archive/commit actually fetched by the build before claiming matching source. | `third-party-notices/piper-phonemize-LICENSE.md` and `third-party-notices/piper-phonemize-uni-algo-LICENSE.md`. | Need original build directory/cache/logs because `refs/heads/pic.zip` is moving. |
| eSpeak NG 1.52.0.1 | Observed piper-phonemize `pic` CMake pins `rhasspy/espeak-ng` commit `0f65aa301e0d6bae5e172cc74197d32a6182200f`; that source declares version 1.52.0.1 and uses GPL-3.0 text. | Include GPL text and publish exact matching source for the shipped eSpeak NG library/data. | `third-party-notices/espeak-ng-COPYING.txt`; source URL recorded for the observed piper-phonemize head. | Need original Piper/piper-phonemize source snapshot or build logs/cache to prove this is the historical candidate's input. |
| ONNX Runtime 1.14.1 | Microsoft ONNX Runtime tag `v1.14.1`, `LICENSE`: MIT, copyright Microsoft Corporation; upstream also publishes `ThirdPartyNotices.txt`. | Include MIT and third-party notices; retain source provenance and verify the candidate’s actual shipped runtime/library/model files. | `third-party-notices/onnxruntime-LICENSE.txt`, `third-party-notices/onnxruntime-ThirdPartyNotices.txt` and source URL in manifest. | Need candidate/build listing to confirm exact installed files and any nested model/source inputs. |
| ICU release-68-2 / DLL package 6.8.2 | Pinned Proton `icu/README.md` names `release-68-2`; Unicode `icu4c/LICENSE` is the ICU copyright/permission notice plus third-party notices. | Include ICU notice; check retained DLL hashes from Proton `icu/README.md`. | `third-party-notices/icu-LICENSE.txt`. | Need candidate listing/hash to verify the DLLs match Proton’s recorded hashes. |
| OpenVR submodule `91825305130f446f82054c1ec3d416321ace0072` | `ValveSoftware/openvr` `LICENSE`: BSD-3-Clause style notice, copyright 2015 Valve Corporation. | Preserve BSD notice; OpenVR source is present in the recursive Proton source snapshot when the snapshot is retained. | `third-party-notices/openvr-LICENSE.txt`. | Verify the candidate source snapshot keeps the recursive submodule and does not drop this notice. |

## Minimum user inputs still needed

Please provide only the smallest private/authorized artifacts or listings needed
to finish verification; do not provide Steam credentials, tokens, game clients,
used prefixes or proprietary user data.

1. The exact local binary candidate name and SHA256, expected to be
   `Proton-HEVC-11.0-2-hevc.4-r1.tar.gz`, plus `SHA256SUMS` and
   `build-manifest.json` from the same output directory.
2. The exact matching source snapshot/source bundle name and SHA256 for that
   candidate, plus the separate committed packaging-recipe archive if it exists.
3. The overlay/source provenance file used for that candidate
   (`build-provenance.json` or equivalent) and any source-build diagnostics/logs
    that identify `obj-piper-*` ExternalProject downloads, especially the resolved
    `piper-phonemize` `pic` commit/archive and whether it matches the observed
    `5ecbb9b59abcffe03a9775ae82491c9ac5037f4d` head.
4. If multi-GB uploads are inconvenient, provide safe directory listings and
   manifests first, for example:
   `tar -tf <candidate>.tar.gz | sort`, `tar -tf <source>.tar.gz | sort`,
   `sha256sum <candidate> <source>`, and the relevant `obj-piper-*/*/src/*`
   directory names/files from the original build work directory.

No GitHub Release, prerelease, merge or public artifact upload is authorized by
these materials alone.
