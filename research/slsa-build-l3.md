# What would it take to require SLSA Build L3 for OSERA patches?

> **Working group review only · Do not merge.** Record decisions in [#145](https://github.com/finos-osera/remediation-standards/issues/145). This research changes no standards, packs or release checks.

**Recommendation.** Target [SLSA v1.2 Build Level 3](https://slsa.dev/spec/v1.2/build-requirements) for every official OSERA release build and rebuild. Start with one producer, one build configuration and a member firm that can repeat the verification offline. [PR #147](https://github.com/finos-osera/remediation-standards/pull/147) proposes the REL-007 text. The lifecycle rules and pilot targets below are OSERA proposals for discussion.

**Current coverage.** The [ratified OSERA-SP-0.1.0 pack](../docs/_data/standard_packs.yml) covers source history, tests, approved producers and publication hygiene. [REL-007](../docs/_standards/rel-007-build-provenance-and-signed-attestation.md) v0.0.1 has two observe-only checks. A release can satisfy the pack without demonstrating even the L1 requirement for binary build provenance. We have no basis here to assign a level to any producer or artifact.

## What exactly would a member firm learn?

Consider an illustrative Java release with two JARs and a BOM. The producer fixes module A and republishes B with a new external POM, as contemplated by the [REL-009-JAVA draft](../docs/_standards/rel-009-java-line-release-and-bom-propagation.md). A single L3 badge on the release would hide a material difference.

| Output | Proposed evidence | Claim the consumer can check |
| --- | --- | --- |
| A, built from patched source | Signed build provenance for the final JAR digest and expected commit, plus assessed builder identity | This build meets the OSERA L3 policy. A rebuild also needs evidence, even if the source is unchanged. |
| B, upstream JAR copied byte for byte where permitted | Document direct reuse and compare the JAR with the trusted upstream digest. Preserve and verify upstream provenance where available. | These bytes match upstream. A checksum alone cannot distinguish a copy from a rebuild. Report the original build level as unknown if unsupported. |
| Rewritten POM and BOM | Record old and new metadata, digests, release identity and publication checks. Cover newly built deliverables with their own provenance. | A claim about generated metadata does not establish how B was built. |
| Alternative case where B is repacked or signed **inside** the JAR | Treat the changed bytes as a new output. Attest the transformation, its upstream input digest and final digest. | An L3 transformation can establish how the new archive was produced. The input keeps its own assurance history. |

**Scope decision.** Should OSERA allow verified upstream copies when original provenance is missing? Requiring proof of L3 compilation for every distributed binary would exclude those copies or require a change to the Java line-release rule. The pilot should report them separately.

## Proposed evidence flow for a new build

```mermaid
flowchart TD
    U["Upstream baseline and patch history"] --> C["Approved release commit"]
    C --> F["Source fitness workflow"]
    C --> B["Producer invokes assessed builder"]
    F -->|Signed check results| G["OSERA promotion gate"]
    B -->|Final bytes and signed build provenance| G
    L["Append-only builder decision log"] --> T["Signed policy and status snapshot"]
    T -->|Signer, builder and allowed configuration| G
    G -->|Promoted bytes and original evidence| R["Distribution repository"]
    G -->|Decision and evidence references| V["Acceptance record and proposed verdict"]
    R -->|Bytes and portable evidence| M["Member verifies offline with local trust roots"]
    V --> M
    T -->|Authenticated updates via controlled transfer| M
```

The [fitness workflow](https://github.com/finos-osera-forks/fitness-checks/blob/d6217a2724871556a42441854418e74366cee1ed/README.md) signs the check result and associates it with the tagged commit **before** the binary exists. The builder then attests the output. The gate compares both accounts of the source and computes the digest from the staged bytes. A member can repeat the comparison after download.

Three signatures can answer different questions. Who ran the source checks? Who signed the upload? Which platform attested the build? An approved producer may use both an assessed release builder and a development runner. The same upload identity can appear in both cases.

## SLSA requirements and gaps

The [Build requirements](https://slsa.dev/spec/v1.2/build-requirements) are cumulative. Each row pairs an existing OSERA control or proposal with evidence we still need to examine. The owner assignments are suggestions.

| SLSA responsibility | OSERA starting point | Evidence to request and proposed owner |
| --- | --- | --- |
| Producer · select a suitable platform and follow a consistent build process | FORK-001–003 and SRC-002 identify the source and patches. [REL-004](../docs/_standards/rel-004-approved-producers.md) deals with producer identity. | **Producer** identifies the release workflow, allowed inputs, builder configuration and any delegated steps for each supported build path. |
| Producer · [distribute provenance](https://slsa.dev/spec/v1.2/distributing-provenance) | REL-007 suggests release evidence references. A verdict alone cannot support independent verification. | **Producer and exchange** demonstrate retrieval of signed provenance for a digest, including access, retention and offline verification material. |
| L1 · provenance exists | REL-007.CHECK-001 observes a signed link to a digest and tag. | **Builder** provides a [provenance statement](https://slsa.dev/spec/v1.2/build-provenance) identifying the output by digest and describing how it was produced. |
| L2 · hosted build and authentic provenance | The fitness signer authenticates the source results. [#57](https://github.com/finos-osera/remediation-standards/issues/57) covers format design. | **Platform operator** shows where every build step runs, how the platform obtains build data and how consumers authenticate the attestation. |
| L3 · provenance resists forgery by build steps | Producer and upload account approval provide no assessment of the build control plane. | **Platform operator** documents which fields the trusted service generates or verifies, any SLSA-permitted tenant inputs, complete external parameters and how signing credentials stay inaccessible to build steps. |
| L3 · isolated environments | [REL-008](../docs/_standards/rel-008-build-security-scanning.md) addresses scanning. Isolation requires separate evidence. | **Platform operator** demonstrates separation from platform secrets and concurrent builds, a fresh environment for every run including same-project builds, cache integrity and capture of permitted remote influence in external parameters. |
| All levels · baseline security practices | No builder review process is defined by REL-007. | **Designated assessor** reviews access, communications, secrets, updates and vulnerability handling across the [platform trust boundary](https://slsa.dev/spec/v1.2/assessing-build-platforms), including delegated services. |

Build L3 does not require hermetic builds, bit-for-bit reproducibility or a complete transitive dependency inventory. OSERA could separately require a trusted binding to the exact patched commit. Reviewers should identify how each builder establishes that binding, especially when the producer supplies a tag or a source archive.

## Two decisions behind a promotion verdict

### 1. Which builder configurations can OSERA trust?

Use the [SLSA verification model](https://slsa.dev/spec/v1.2/verifying-artifacts). Have a designated assessor record the verified signing identity and `builder.id` together, the maximum trusted level, applicable configuration, assessment evidence, effective dates and revocation policy. Document who approves changes and when reassessment is due. Keep producer authorization under [#56](https://github.com/finos-osera/remediation-standards/issues/56) separate. A builder's self-declared level cannot grant trust.

### 2. Does this particular binary meet that policy?

The gate and a member firm should be able to perform these checks independently using the same release expectations.

1. Resolve the expected repository, release commit, build type and allowed parameters from approved policy and release evidence independently of the submitted provenance.
2. Verify the attestation signature and predicate type. For the proposed in-toto format use `https://slsa.dev/provenance/v1`. Match a statement subject to the SHA-256 of each actual binary, including every classifier or variant in scope.
3. Check the signer and builder pair against the effective trust record. Compare the repository, immutable commit, `buildType` and `externalParameters` with expectations. Require the platform to verify the source binding. Flag unknown parameters and missing source bindings.
4. Retain the policy version, pack, artifact and provenance digests, assessment reference, result and reason with the [proposed REL-005 acceptance record](../docs/_standards/rel-005-artifact-publication-hygiene.md). Link the original evidence from the [proposed REL-010 verdict](https://github.com/finos-osera/remediation-standards/pull/136). Confirm the published bytes match the verified bytes.

REL-005 v0.2.1 is a draft. The ratified pack pins v0.1.0. REL-010 is under review. [#35](https://github.com/finos-osera/remediation-standards/issues/35) tracks scanning independently.

## Built yesterday, revoked today

Suppose the platform builds A on Monday. On Tuesday at 12:00 UTC the policy authority revokes its approval. The [review question](https://github.com/finos-osera/remediation-standards/issues/145#issuecomment-7890717276) needs two times and a reason. When did the gate promote A? Which builds does the decision affect?

| Test | Expected result under the proposal |
| --- | --- |
| Promoted Monday, builder retired Tuesday | Preserve Monday's decision and its supporting policy. The retirement alone does not invalidate that claim. |
| Built Monday, first promoted or promoted again at or after the cutoff | Current trust fails even with a valid Monday signature. Record that enforcement would withhold promotion. |
| Promoted Monday, compromise disclosed Tuesday with exposure starting Sunday | Preserve Monday's record. Publish an alert for the affected digest and suspend reliance pending reassessment. Treat an uncertain exposure window as unresolved. |

Have a designated authority record approvals, renewals, suspensions and revocations in an append-only transparency log. Bind each decision to the signer, builder and configuration, assessment, level, actor, reason, effective interval and time recorded. Separate the incident window from the time of disclosure. Publish signed checkpoints and retain the history needed to audit changes. Test expiration, a configuration change and a fresh approval without erasing the intervening gap.

## Air-gapped verification

1. Export the artifact and its [#57 evidence bundle](https://github.com/finos-osera/remediation-standards/issues/57). Include the original signed provenance, verification keys or certificates, required time and log proofs, authenticated release expectations, promotion record and policy version. Include a signed status snapshot with its issue time, expiry and builder log checkpoint.
2. Disconnect the verifier. Use independently installed trust roots, a trusted clock and the member's freshness policy. Repeat the digest, signature, source, parameter and builder checks. Record the historical result separately from the status **as of** the imported snapshot.
3. Import a newer signed snapshot through the firm's controlled transfer process. Replay Tuesday's two decisions against Monday's bytes. Reject a tampered bundle or rollback to an older checkpoint. With expired status, show the historical result and withhold a current pass until refreshed. No offline verifier can see a revocation issued after its last update.

## Pilot and rollout

**Define the policy.** For the OSERA-SP-0.2.0 discussion, use #57 to agree the evidence format and publish a positive example plus failure fixtures. Ask the working group to name the builder assessor and decide the upstream-copy policy in #145.

**Run in observe mode.** Invite ControlPlane and Moderne to identify one representative Java build and a member firm to verify the download. Participation and infrastructure readiness are unconfirmed. Test the following cases against the same policy.

| Pilot input | Expected observation |
| --- | --- |
| Expected commit, trusted L3 configuration, matching bytes and valid provenance | Gate and member independently confirm the same digest and policy result. |
| Valid fitness result but no binary provenance | Evidence missing. No L3 claim. |
| Bytes changed after attestation, invalid signature or wrong predicate | Verification fails with the specific reason. |
| Valid signature but unknown signer/builder pair, revoked approval or L2 ceiling | Insufficient trust for L3. |
| Different commit, repository, workflow or unexpected parameter | Build differs from approved expectations. |
| Upstream copy, rewritten metadata or repacked JAR | Report each under its own scope rule. A changed JAR fails the byte-identical test. |
| Original provenance unavailable to a consumer | Record a distribution gap even if the gate verified it earlier. |

### Proposed pilot exit criteria

Agree the paths and targets **before** collecting results. These starting values are open for review in [#145](https://github.com/finos-osera/remediation-standards/issues/145). Report counts and percentages for each producer, ecosystem and builder configuration. Count a submission once, excluding retries and synthetic tests from production rates.

| Measure | Proposed threshold for discussing enforcement |
| --- | --- |
| Observation window and sample | At least 30 consecutive days, 100 in-scope built outputs and 20 independently confirmed compliant release submissions per path. Extend the pilot for smaller samples. |
| Verification coverage | At least 99% of all submitted in-scope built outputs pass checks 001, 003 and 004. Include unsupported builds and missing evidence in the denominator. List proven copies separately and resolve all unknown origins before exit. |
| False-block rate | 0% observed. Divide compliant submissions the proposed gate would incorrectly withhold by all independently confirmed compliant submissions. Have a reviewer adjudicate disputed cases against the same policy and evidence before exit. |
| Agreement and failure cases | A member repeats a real download verification offline on every path. All test cases above, including revocation and stale status, produce the expected result. No invalid case receives a pass. |

For example, 99 verified builds out of 100 meet the coverage target. One incorrect hold in 20 compliant releases is 5%, so that path stays in observation. Report the cause of every gap and the owner of each fix. A small sample with zero observed errors cannot establish a zero error rate in production.

**Decisions for the working group.** Name the assessor, policy authority, incident contact and pilot participants. Agree the revocation rules, maximum offline age, refresh process, treatment of copies, sample sizes and thresholds. Identify any untested paths before considering rollout. Under the [fitness rules](../docs/fitness/index.md), meeting the pilot targets only triggers review. Only a [later ratified pack](../docs/lifecycle/index.md) could require a verified pass for every applicable output. The aggregate target grants no individual exemption.
