# Matching-source recovery and portable rebuild

This document describes the evidence needed to rebuild a candidate. It is not
a claim that the current local candidate is reproducible or release-ready.

1. Freeze the exact binary archive, `SHA256SUMS`, `build-manifest.json`, source
   snapshot, build logs, SDK image digest, toolchain versions, and test record.
   Keep the original source-build revision separate from the later packaging
   recipe revision.
2. Recover inputs from the pinned Proton/Wine commits and their download/build
   rules, not from current or latest upstream versions. Record recursive
   submodules, generated files, local patches, and every prebuilt input.
3. For Wine, preserve the patched source tree and a portable recipe that does
   not depend on runner-specific absolute paths. For Mono, Gecko, Xalia and the
   Piper chain, record the exact input/source relationship and nested
   dependencies separately.
4. For Rust workspaces, run `cargo vendor --locked` in each matching workspace
   (use `--sync` for additional workspace manifests), preserve the existing
   Cargo configuration and Rust toolchain, and inventory the resulting shipped
   crates. Vendoring is source collection, not a license review.
5. Assemble durable delivery of binary, corresponding source, recipe,
   manifest, checksums, notices, and logs. Expiring CI artifacts are not a
   substitute for durable source delivery.

The source-driven route is `tools/build-source-candidate.sh`; the existing
overlay route is `tools/package-proton.sh`. Neither executes candidate binaries
or publishes a release. `tools/check-release-materials.py` performs bounded
structural checks:

```sh
python3 tools/check-release-materials.py --mode inventory
python3 tools/check-release-materials.py --mode candidate \
  --candidate-root /path/to/candidate --source-root /path/to/source \
  --manifest /path/to/build-manifest.json
python3 tools/check-release-materials.py --mode strict \
  --candidate-root /path/to/candidate --source-root /path/to/source \
  --manifest /path/to/build-manifest.json
```

Strict mode requires explicit human review evidence and matching files. It
cannot prove legal compliance, source-to-binary equivalence, inventory
completeness, absence of credentials/proprietary clients, or hardware behavior.
Those conclusions require human review of the frozen final archive. If the
matching original source cannot be recovered, stop and document the blocker;
the alternative is a newly built, separately hashed, and retested candidate,
not a relabeled snapshot.
