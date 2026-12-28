---
title: Definitions
permalink: /definitions/
---

## Patch

A security or reliability change applied to an upstream software line for OSERA-compatible remediation.

## Backpatch

A patch applied to an older software line that is not receiving the same fix through normal upstream maintenance. This remains a useful descriptive term, but the proposed OSERA naming conventions use `patch-*`, `patch/`, and `+patch.baseline` so the standards can cover broader remediation workflows.

## Patch provider

An organization or participant that produces, validates, publishes, or contributes OSERA-compatible patches.

## Recipient

An enterprise, vendor, or other downstream consumer that evaluates and applies OSERA-compatible patches.

## Baseline tag

The tag identifying the original source state from which a patch line begins, using the `v<VERSION>+patch.baseline` scheme.

## Remediation set

An immutable, versioned set of exact artifact versions and associated remediation evidence, with a supported adoption procedure and declared dependency scope under [REL-009]({{ site.baseurl }}/standards/rel-009-line-release-and-bom-propagation/). Its representation is defined by the applicable ecosystem profile.

## Line

In [REL-009-JAVA]({{ site.baseurl }}/standards/rel-009-java-line-release-and-bom-propagation/), the set of artifacts an upstream project releases together under one version: a BOM and the artifacts it manages at its own version, or a BOM-less set that downstream BOMs version through one property. A line is the unit a patch releases, and every supported BOM that pins it releases again to pin the new version.

## Approved producer

A producer approved by the standards group or other agreed OSERA governance process to publish official OSERA artifacts for a named standards pack.

## Build provenance

A signed account of how a build platform produced specific outputs, identified by digest. Under the [REL-007 proposal]({{ site.baseurl }}/standards/rel-007-build-provenance-and-signed-attestation/), a recipient can check the downloaded bytes against the expected source and build process. A signed source fitness result describes the checks performed on a commit.

## Trusted builder

A build platform configuration that a verifier trusts up to an assessed SLSA Build level for a defined period. The verifier checks the signing identity and builder identifier together. One approved producer may use multiple configurations with different trust levels. The [REL-007 proposal]({{ site.baseurl }}/standards/rel-007-build-provenance-and-signed-attestation/#builder-trust-and-revocation) distinguishes the original promotion decision from later changes to trust.

## Builder trust snapshot

A signed, time-limited record of builder approvals, revocations and incident notices as of a particular checkpoint in the decision log. A checkpoint identifies the history covered by the snapshot. An [offline verifier]({{ site.baseurl }}/standards/rel-007-build-provenance-and-signed-attestation/#offline-verification) can authenticate that history using independently trusted keys and report how recent its information is.

## Patch basis

The reason and source for a patch change. A patch basis can be an upstream commit backported to an older line, or a provider-developed fix where no upstream fix exists.

## Recipient evidence

Metadata and human-readable guidance that helps recipients understand what changed, why it changed, and what they should test before adopting the patch.

## JavaScript package profile (proposed)

The `-JAVASCRIPT` profiles specialize generic requirements for npm ecosystem packages, including TypeScript libraries published as JavaScript. The proposed [JavaScript remediation set]({{ site.baseurl }}/standards/rel-009-javascript-coordinated-adoption/) binds exact package identities and digests to supported consumer changes; it does not inherit Java's BOM or whole-line republication mechanism. See the [PR review brief](https://github.com/finos-osera/remediation-standards/pull/99#issuecomment-6321428330) for experimental status and evidence gaps.

## Newly authored and imported files

For the proposed [SRC-003 revision]({{ site.baseurl }}/standards/src-003-license-headers/), a newly authored file is created by the patch producer rather than copied or derived from existing upstream content. A file newly added to Git can instead be an upstream import. Record origin evidence before applying the new-file attribution default; existing notices remain preserved on imported, derived and modified content.
