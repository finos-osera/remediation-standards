---
schema-version: 0.1.0
sequence: 270
standard_id: REL-007
title: Build Provenance and Signed Attestation
summary: Every artifact built or rebuilt for an official OSERA release must meet
  SLSA v1.2 Build Level 3. The proposed checks initially run in observe mode.
doc-status: Pre-Draft
standard-version: 0.1.0
candidate-pack: OSERA-SP-0.2.0 observe
ratified-in: Not ratified
ratified-date: Not ratified
fitness-role: Observe-only check
type: REL
category: Release Process
applies-to:
- Patch providers
- Repository operators
- Enterprise recipients
requirements:
- id: REL-007.REQ-001
  level: MUST
  text: Every artifact built or rebuilt for an official OSERA release must meet
    SLSA v1.2 Build Level 3. Producers must supply signed build provenance binding
    each final output digest to the expected repository, release tag's resolved
    commit and build process. Any claim of unchanged reuse must be evidenced.
  checkability: partially-automated
  checks:
  - id: REL-007.CHECK-001
    title: Every built output has signed Build L3 provenance for its exact bytes and source
    type: release-evidence
    severity: observe
    implementation: osera-fitness.rel007.signed_build_attestation
    evidence:
    - release_inventory
    - artifact_origin
    - artifact_digest
    - source_repository
    - source_tag
    - source_commit
    - build_provenance
    - attestation_signature
- id: REL-007.REQ-002
  level: SHOULD
  text: The attestation should reference SBOM, VEX, test evidence, and license audit
    material for the release.
  checkability: manual
  checks:
  - id: REL-007.CHECK-002
    title: Attestation references release evidence bundle
    type: release-evidence
    severity: observe
    implementation: osera-fitness.rel007.evidence_bundle_references
    evidence:
    - sbom
    - vex
    - test_evidence
    - license_audit
- id: REL-007.REQ-003
  level: MUST
  text: Before promotion the gate must verify each build against independently
    established source and build expectations and a versioned policy trusting
    the signer and builder configuration at Build L3. It must retain the result.
  checkability: partially-automated
  checks:
  - id: REL-007.CHECK-003
    title: The gate verifies Build L3 trust and release expectations per output
    type: publication-gate
    severity: observe
    implementation: osera-fitness.rel007.verify_build_provenance
    evidence:
    - artifact_digest
    - provenance_digest
    - signer_identity
    - builder_id
    - builder_assessment
    - trust_policy_version
    - build_type
    - external_parameters
    - verification_result
- id: REL-007.REQ-004
  level: MUST
  text: Producers must make the original signed build provenance and verification
    material available to recipients for independent verification of each built
    artifact for as long as it is distributed.
  checkability: partially-automated
  checks:
  - id: REL-007.CHECK-004
    title: Recipients can retrieve and verify provenance for the distributed artifact
    type: release-evidence
    severity: observe
    implementation: osera-fitness.rel007.provenance_distribution
    evidence:
    - artifact_digest
    - provenance_reference
    - provenance_digest
    - verification_material
    - retrieval_result
---

## Requirement

**Every artifact built or rebuilt by or on behalf of a producer for an official OSERA release MUST meet [SLSA v1.2 Build Level 3](https://slsa.dev/spec/v1.2/build-requirements).** This includes every patched binary. The linked producer and build platform requirements apply in full.

Version 0.1.0 proposes this requirement for [working group review](https://github.com/finos-osera/remediation-standards/issues/145). The requirement defines what passes. The [enforcement phase](#phased-enforcement) determines whether a failure prevents promotion.

### Which outputs count?

Evaluate each release artifact, including each classifier, platform variant, generated package and archive. A rebuild of unchanged source is a build, even if it produces identical bytes. Delegating a build or inheriting test evidence does not remove this obligation.

| Operation | Required treatment |
| --- | --- |
| Compile, assemble, bundle or rebuild | Cover each final output digest with provenance for that build. One statement may cover multiple outputs of the same build. |
| Repackage an existing artifact or modify bytes after compilation | Cover the transformation at L3, identify its input digest and bind the final bytes. Every preceding OSERA build remains in scope. Repackaging cannot establish the assurance level of an upstream build. |
| Copy an existing artifact without building it | Where separately permitted, record the original coordinate, origin, independently verified digest and evidence of direct reuse. Preserve any original provenance. Make no new OSERA build claim for that copy. Apply the build requirement to any newly generated deliverables alongside it. |

The gate MUST account for every release output. A matching checksum alone cannot distinguish copying from rebuilding. Unknown origin MUST remain unresolved. This standard grants no permission to redistribute upstream binaries. The [Java line-release proposal]({{ site.baseurl }}/standards/rel-009-java-line-release-and-bom-propagation/#requirement) specifies byte equality for unchanged members. Its checksum rule cannot waive L3 for a rebuild.

The release artifacts are the outputs under evaluation. Detached signatures, checksums and attestations used to verify them do not recursively require their own attestations.

## Signed build provenance

For each build the producer MUST supply signed [SLSA Build Provenance](https://slsa.dev/spec/v1.2/build-provenance) with predicate type `https://slsa.dev/provenance/v1`. A statement subject MUST match the SHA-256 of each final artifact it covers. The platform MUST establish the canonical source repository and immutable commit corresponding to the release tag, the build type and the external parameters. A tag name or a producer-supplied commit string alone is insufficient.

The attestation SHOULD reference the release SBOM, VEX, test evidence and license audit. The [signed fitness-result work](https://github.com/finos-osera/remediation-standards/issues/57) covers a separate statement about checks performed on the source.

## Verification before promotion

The publication gate MUST [verify the provenance](https://slsa.dev/spec/v1.2/verifying-artifacts) before promotion using expectations established independently of the submitted statement.

1. Compute the digest from the staged bytes. Verify the signature, predicate type and matching subject. Ensure the bytes promoted are the bytes checked.
2. Check the verified signer and `builder.id` together against the effective trust policy. The policy MUST identify the assessed configuration, maximum trusted level, [assessment evidence](https://slsa.dev/spec/v1.2/assessing-build-platforms) and validity or revocation status. Require current trust at L3 for that configuration. [Producer approval]({{ site.baseurl }}/standards/rel-004-approved-producers/) alone cannot grant builder trust.
3. Compare repository and platform-verified commit with the release tag resolved by the gate. Check `buildType`, workflow and `externalParameters` against the allowed build definition. Reject unknown or disallowed parameters.
4. Retain the decision per output with the evidence described below. A valid signature from a builder trusted only at L2 cannot satisfy this requirement.

## Independent verification

The producer MUST make the original signed provenance, verification material and applicable policy references available by artifact digest for as long as the artifact is distributed. The producer may delegate [distribution](https://slsa.dev/spec/v1.2/distributing-provenance) to the repository operator. Recipients must be able to verify the downloaded bytes independently using their own trusted policy source. A promotion verdict alone is insufficient.

## Phased enforcement

| Phase | Gate behavior |
| --- | --- |
| OSERA-SP-0.1.0 | Keep REL-007 0.0.1 and its two original observe checks. No reevaluation of prior releases is required. |
| Proposed OSERA-SP-0.2.0 observation | Evaluate all four checks below, retain gaps and report what would prevent promotion. REL-007 findings alone MUST NOT block promotion or waive another blocking check. |
| Future enforcement | Only a later ratified pack explicitly selecting the applicable versions and blocking checks can activate enforcement. Once active, the gate MUST withhold promotion if any required output lacks a verified pass on an applicable mandatory check. The evidence bundle recommendation remains separate. |

Before proposing enforcement, demonstrate independent verification on representative producer build paths, exercise [failure cases]({{ site.baseurl }}/examples/release-sidecars/#build-provenance-review-cases) and report unresolved coverage to the working group. No date or automatic transition is implied.

## Observe-mode evidence

Record the pack, standard version, check ID, artifact identity, origin, SHA-256, producer and outcome with reasons. For builds retain the source tag and resolved commit, original signed provenance and its digest, signer, builder, applicable trust policy and assessment, expected and observed build configuration, and recipient retrieval result. Record missing evidence explicitly. See the [fitness guidance]({{ site.baseurl }}/fitness/#build-level-3-observations) for outcome handling.

## Rationale

[REL-005 publication checks]({{ site.baseurl }}/standards/rel-005-artifact-publication-hygiene/#scope-boundary) bind uploaded files to a release. [REL-001]({{ site.baseurl }}/standards/rel-001-test-provenance/#test-report-digest-binding) binds test reports. Neither proves which build produced the downloaded bytes. REL-007 connects those bytes to the source and an assessed builder without requiring reproducible builds.
