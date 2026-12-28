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
  text: Before promotion the gate must verify each build against independent
    source and build expectations and an auditable, versioned trust policy.
    The signer and builder configuration must be trusted at Build L3 at build
    time and at promotion. The gate must retain the decision and its basis.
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
    - builder_decision_log_checkpoint
    - build_time_evidence
    - promotion_time
    - builder_status
    - build_type
    - external_parameters
    - verification_result
- id: REL-007.REQ-004
  level: MUST
  text: While distributing each built artifact, producers must provide its
    original signed provenance, a portable verification bundle and access to
    authenticated status updates so recipients can verify it offline.
  checkability: partially-automated
  checks:
  - id: REL-007.CHECK-004
    title: Recipients can retrieve the evidence and verify the distributed artifact offline
    type: release-evidence
    severity: observe
    implementation: osera-fitness.rel007.provenance_distribution
    evidence:
    - artifact_digest
    - provenance_reference
    - provenance_digest
    - verification_material
    - retrieval_result
    - policy_snapshot
    - status_as_of
    - status_expires_at
    - offline_verification_result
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
2. Check the verified signer and `builder.id` together under the [builder trust policy](#builder-trust-and-revocation). Establish L3 approval for the exact configuration at build time and again at promotion. Use authenticated platform time evidence and the gate's own decision time. A producer-supplied date alone is insufficient. [Producer approval]({{ site.baseurl }}/standards/rel-004-approved-producers/) alone cannot grant builder trust.
3. Compare repository and platform-verified commit with the release tag resolved by the gate. Check `buildType`, workflow and `externalParameters` against the allowed build definition. Reject unknown or disallowed parameters.
4. Retain the decision per output with the evidence described below. If promotion is delayed, refresh the trust check before publishing. A valid signature from a builder trusted only at L2 cannot satisfy this requirement.

### Builder trust and revocation

The OSERA policy MUST name who assesses builders, who can approve, renew, suspend or revoke trust, and who handles incident notices. The assessor MUST review the [platform and its configuration](https://slsa.dev/spec/v1.2/assessing-build-platforms) before approval, at renewal and after a material change. A new configuration needs its own assessment.

If the authority can no longer substantiate L3, it MUST suspend approval pending review or revoke it and issue an updated signed status snapshot. Expiration, suspension or revocation ends eligibility at the effective cutoff. Restoring trust requires a new recorded approval.

The authority MUST publish an append-only transparency log of these decisions. Each entry identifies the signer, builder, configuration, maximum level, assessment reference, decision maker, reason, time recorded and effective interval. A signed checkpoint MUST let reviewers verify the relevant entries and continuity with earlier checkpoints. Link each policy version to its checkpoint. Record corrections as new entries. These OSERA rules leave the choice of log technology open.

**What happens to yesterday's release?** A routine retirement today leaves yesterday's valid promotion and its historical L3 claim intact. A build from yesterday awaiting promotion today fails CHECK-003 at or after the cutoff. The same rule applies to a new promotion of previously accepted bytes.

If a compromise may affect earlier builds, the incident authority MUST publish the suspected exposure interval and identify affected digests, including any whose exposure cannot be ruled out. Notify recipients through the status update channel. Preserve the original decision and flag affected claims as unresolved until reassessed. Record the outcome and evidence separately. A later approval cannot by itself clear an earlier incident.

## Independent verification

For as long as the artifact is distributed, the producer MUST make a portable verification bundle available by artifact digest and provide access to refreshed status snapshots. The producer may delegate [distribution](https://slsa.dev/spec/v1.2/distributing-provenance) to the repository operator. A promotion verdict alone is insufficient.

### Offline verification

Recipients MUST be able to repeat the checks without network access. Test the staged bundle using the proposed decision before promotion. Publish the final decision with the release. The [evidence format proposal](https://github.com/finos-osera/remediation-standards/issues/57) must support two distinct questions.

| Question | Required material |
| --- | --- |
| What did the gate verify at promotion? | Original signed provenance, keys or certificate chain, required timestamp and log proofs, authenticated release and build expectations, and a decision record binding the artifact and provenance digests to the times, policy version, assessment and checkpoint used. Include the corresponding policy and decision history. |
| What has changed since then? | A separately refreshable signed snapshot of builder status, revocations and incident notices, with its policy version, checkpoint, issue time and expiry. Include the proofs needed to verify entries and continuity offline. |

The verifier MUST use independently trusted roots, release expectations and a trusted clock. It MUST authenticate each import, reject rollback of current status and apply the stricter of snapshot expiry and the verifier's maximum age. A bundle cannot authorize its own trust roots.

Report the historical result separately from status **as of** the imported snapshot. A disconnected verifier cannot rule out later events. Missing or stale status MUST NOT yield a current pass. Refresh through a controlled transfer and repeat verification. Preserve the earlier evidence for audit.

## Phased enforcement

| Phase | Gate behavior |
| --- | --- |
| OSERA-SP-0.1.0 | Keep REL-007 0.0.1 and its two original observe checks. No reevaluation of prior releases is required. |
| Proposed OSERA-SP-0.2.0 observation | Evaluate all four checks below, retain gaps and report what would prevent promotion. REL-007 findings alone MUST NOT block promotion or waive another blocking check. |
| Future enforcement | Only a later ratified pack explicitly selecting the applicable versions and blocking checks can activate enforcement. Once active, the gate MUST withhold promotion if any required output lacks a verified pass on an applicable mandatory check. CHECK-002 still recommends references to SBOM, VEX, test and license evidence. |

Before the pilot, agree the observation period, minimum samples, coverage and false-block thresholds for each build path. Before proposing enforcement, report [measured outcomes]({{ site.baseurl }}/fitness/#build-level-3-observations), demonstrate offline verification and exercise the [failure cases]({{ site.baseurl }}/examples/release-sidecars/#build-provenance-review-cases). Meeting a target triggers review only.

## Observe-mode evidence

Record the pack, standard version, check ID, artifact identity, origin, SHA-256, producer and outcome with reasons. For builds retain the tag and resolved commit, original signed provenance and its digest, signer, builder, expected and observed configuration, build time evidence, promotion decision time, policy version, assessment and log checkpoint. Record the status and its validity period, retrieval and offline results, and missing evidence. See the [fitness guidance]({{ site.baseurl }}/fitness/#build-level-3-observations) for outcome handling.

## Rationale

[REL-005 publication checks]({{ site.baseurl }}/standards/rel-005-artifact-publication-hygiene/#scope-boundary) bind uploaded files to a release. [REL-001]({{ site.baseurl }}/standards/rel-001-test-provenance/#test-report-digest-binding) binds test reports. Neither proves which build produced the downloaded bytes. REL-007 connects those bytes to the source and an assessed builder without requiring reproducible builds.
