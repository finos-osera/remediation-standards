---
schema-version: 0.1.0
sequence: 300
standard_id: REL-010
title: Promotion Verdict Sidecar
summary: The promotion pipeline publishes a versioned verdict beside each released artifact, binding check outcomes and retained evidence to the exact evaluated bytes.
doc-status: Pre-Draft
standard-version: 0.0.1
candidate-pack: Not assigned
ratified-in: Not ratified
ratified-date: Not ratified
fitness-role: Proposed promotion-pipeline checks
type: REL
category: Release Process
applies-to:
- Promotion pipeline operators
- Repository operators
- Enterprise recipients
requirements:
- id: REL-010.REQ-001
  level: MUST
  text: The promotion pipeline must produce a schema-versioned JSON verdict identifying the exact pack, standard versions, effective check IDs, blocking roles, outcomes, expected and observed values, and retained evidence; incomplete blocking evaluation must not authorize promotion.
  checkability: automated
  checks:
  - id: REL-010.CHECK-001
    title: Verdict is complete and consistent with the evaluated pack
    type: release-evidence
    severity: blocking
    implementation: osera-exchange.rel010.verdict_contract
    evidence:
    - verdict_json
    - schema_validation
    - retained_pack_definition
    - effective_check_reconciliation
- id: REL-010.REQ-002
  level: MUST
  text: The verdict must bind the source revision, producer and registry reference, evaluator identity and version, and artifact and evidence SHA-256 digests to the evaluation; changing bytes or reevaluating a release must create a separate record.
  checkability: automated
  checks:
  - id: REL-010.CHECK-002
    title: Verdict subjects and evidence match evaluated bytes
    type: release-evidence
    severity: blocking
    implementation: osera-exchange.rel010.verdict_binding
    evidence:
    - calculated_artifact_digests
    - retained_evidence_digests
    - source_revision
    - producer_registry_reference
    - evaluator_identity
- id: REL-010.REQ-003
  level: MUST
  text: Repository operators must publish the pipeline-generated verdict at the artifact filename plus .osera-verdict.json in the same release location, with transactional publication and immutable retention; producer uploads must not substitute for the pipeline verdict.
  checkability: automated
  checks:
  - id: REL-010.CHECK-003
    title: Authoritative verdict accompanies the promoted artifact
    type: publication
    severity: blocking
    implementation: osera-exchange.rel010.verdict_publication
    evidence:
    - artifact_and_sidecar_locations
    - promotion_transaction_record
    - sidecar_digest
    - retained_acceptance_record
---

## Scope

This proposal defines a portable representation of the promotion decision and its artifact-adjacent publication. It complements [REL-005 acceptance records]({{ site.baseurl }}/standards/rel-005-artifact-publication-hygiene/#retained-acceptance-record); its independent format and discovery checks do not replace the package inventory or producer-signature checks. No ratified pack includes REL-010. Proposed field names and filenames require implementation review; they are not a claim about an existing deployment's exact schema.

The promotion pipeline produces the verdict after evaluating producer evidence and its own gate checks. Patch producers do not author the authoritative verdict. A producer-supplied publisher manifest lists intended input files; it is not the gate's output and cannot authorize promotion. Standardizing that manifest is outside this proposal.

## JSON contract and evaluation

Use [schema version 0.1.0]({{ site.baseurl }}/schemas/osera-promotion-verdict-0.1.0.schema.json). The canonical record includes a unique evaluation ID and timestamp, evaluator name/version, source repository/tag/commit, producer and registry reference, observed upload account, exact pack ID and SHA-256, artifact subjects and evidence references, and per-check results. Preserve copied registry account metadata when required by the targeted REL-004 version; this format introduces no new account-binding rule.

Each check records full standard, version, requirement and check IDs, whether it blocks under the targeted pack, status, expected and observed values, and evidence references. Allowed statuses are `pass`, `warn`, `fail`, `not-tested`, `not-applicable` and `manual-evidence-required`. References include location and SHA-256 of retained bytes, not just mutable URLs. Evidence can include fitness results, VEX, SBOM, test reports, manifests and provenance. The JSON is authoritative; an optional CSV audit export MUST preserve evaluation/subject identities, all check rows, statuses and evidence references, and identify the canonical JSON and digest.

The pipeline MUST reconcile the complete effective check set against the retained pack, including profile overrides and additions. A syntactically valid subset of checks cannot establish alignment. Every effective check must appear exactly once across `checks` and `transaction_checks`; its standard version and blocking role must match that pack. `transaction_checks` declares the checks whose outcomes are recorded in the external promotion receipt, not premature results in the sidecar. All required artifact subjects must be covered.

A `promote` decision authorizes the publication transaction only; it does not claim that publication has completed. It requires each pre-publication blocking check to pass, or to be `not-applicable` with evidence and permission from its standard. A blocking `warn`, `fail`, `not-tested` or `manual-evidence-required` cannot authorize promotion. Failed blocking checks require `reject`; incomplete evaluation without a blocking failure requires `pending`. Observe/advisory findings remain visible and do not acquire blocking force through aggregation. A nonempty rationale is required for every status other than `pass`; a rationale alone cannot waive a check. Schema validation is structural; evidence verification and pack reconciliation are additional requirements.

## Artifact binding, discovery and retention

For each promoted content artifact, publish `<artifact-filename>.osera-verdict.json` in the same release location. For example, `sample-1.2.3.jar.osera-verdict.json` accompanies `sample-1.2.3.jar`. This convention also covers primary metadata-only artifacts. A multi-artifact verdict may be copied alongside multiple subjects, but each copy must contain the corresponding filename, size and SHA-256, and all copies for the same evaluation must have identical bytes. Signature/checksum companions need not recursively receive sidecars.

Reserve the suffix for pipeline output. Reject or isolate a conflicting producer upload; never overwrite or accept it as the authoritative verdict. Verify actual artifact bytes and every evidence digest. Hash the finalized verdict in the external acceptance/transaction record; do not place the verdict's own digest inside itself. No artifact hash may change between evaluation and publication.

Artifact visibility and sidecar visibility MUST be committed together, or publication must remain incomplete until both are retrievable. Retain failed/pending decisions with the evaluation record; do not expose a release as accepted when its authoritative verdict is missing. The pipeline's transaction record independently verifies sidecar publication and retention. It must not fabricate a successful post-publication check inside an earlier verdict: publication checks are completed in the transaction receipt, with their IDs/results and the finalized verdict digest, as part of the complete acceptance record. Checks included in the sidecar describe the pre-publication evaluation; the retained pack reconciliation explicitly identifies transaction-stage checks and their receipt evidence.

Keep the original accepted verdict and evidence available as long as the release is distributed. Later reevaluation gets a new evaluation ID and an immutable record; it must not overwrite the original artifact-adjacent verdict. A separate index may expose later evaluations while preserving their identities and original decision history.

## Relationship to other evidence

The verdict reports a pipeline decision. It does not replace vulnerability assertions in VEX, component inventory in an SBOM, or source-to-binary proof in [REL-007]({{ site.baseurl }}/standards/rel-007-build-provenance-and-signed-attestation/). An upstream `not_affected` VEX statement without an exchange artifact is not, by itself, a promotion verdict subject.

A JSON file or SHA-256 alone does not authenticate its author. Retain the verified fitness-result signature evidence required by the targeted pack. This proposal does not choose a new signature envelope, trust root or signed-result format, or change REL-007's observe role. Access controls and any public metadata catalog are separate operational policies; publication here means artifact-adjacent availability to its authorized recipients.

## Compatibility and transition

Existing `verdict.json` records remain valid under their original acceptance criteria. Do not rename, rewrite or invent missing historical evidence. For new evaluations targeting a pack that adopts this contract, a legacy alias may be published only if byte-identical to the canonical sidecar. A legacy-format adapter must validate the mapped data, preserve the original input and digest as evidence, and report unavailable fields or checks as unresolved rather than synthesize a pass. No historical backfill is required.

See the [illustrative verdict and validation cases]({{ site.baseurl }}/examples/promotion-verdict/). Filename, schema and transition details remain proposals for review, not ratified deployment instructions.
