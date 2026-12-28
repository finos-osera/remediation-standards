---
title: Fitness Function
permalink: /fitness/
---

The v0.1.0 fitness function should measure alignment to a standard pack, not certify a provider or repository. This keeps the first gate useful for implementers without implying a mature accreditation regime before the working group has agreed one.

## Scope

The first fitness function evaluates a single patch repository and one published patch release against a named standards pack, for example `OSERA-SP-0.1.0`.

The result SHOULD identify the standards-pack version, each standard version tested, each check ID, the commit tested, the artifact digest when an artifact exists, the evidence inspected, and whether every check is `pass`, `warn`, `fail`, `not-tested`, `not-applicable`, or `manual-evidence-required`.

Blocking checks determine whether an artifact can claim `OSERA-SP-0.1.0` alignment. Observe-mode checks SHOULD run during the same gate, but their results collect implementation data for `OSERA-SP-0.2.0` and SHOULD NOT block the v0.1.0 gate unless included as blocking checks in a later ratified pack.

## Blocking checks

The following checks define OSERA-SP-0.1.0 alignment. REL-003 is the generic naming requirement; REL-003-JAVA supplies the Java specialization. For Java, same-number profile checks replace the corresponding base checks, as described in the [profile lifecycle]({{ site.baseurl }}/lifecycle/#profile-extension-and-overrides).

| Standard | v0.1.0 check |
| --- | --- |
| STD-001 | Standard sources carry validated metadata and generate current catalogs with valid pack and check references. |
| FORK-001 | Repository is public under `finos-osera` and named `patch-<upstream-or-artifact-name>`. |
| FORK-002 | Patch work happens on a `patch/<version>` branch for the supported line. |
| FORK-003 | Baseline source commit is tagged `v<VERSION>+patch.baseline`. |
| SRC-002 | Backport evidence links to upstream commit, commit range, pull request, advisory, or release note. |
| SRC-003 | New files match the nearest existing file of the same type in the same module, ignoring years and whitespace; result is `not-applicable` where no local header convention exists. |
| REL-001 | Release evidence records tested commit, runtime, test command or suite, published unit-test report artifact, and no failed tests. |
| REL-002 | Release evidence records bytecode level and how it was checked against the prior released artifact. |
| REL-003 | Release tag, artifact version, vulnerability feeds, and release evidence use the applicable patch version naming profile, or the default SemVer form where no profile exists. |
| REL-003-JAVA | Java release tag and artifact version use the ratified Java patch version naming pattern selected from compatibility evidence and match Maven/feed purls. |
| REL-004 | Producer identity is approved for the targeted standards pack and recorded in release evidence. |
| REL-005 | Package files, checksums, and package metadata are present and internally consistent. |
| FEED-001 | OpenVEX and CycloneDX feed data can identify vulnerability, patched artifact, release, baseline, and provenance. |

## Advisory and observe checks

| Standard | Mode | Check |
| --- | --- |
| EVD-001 | Observe | Recipient guidance describes what changed and what surface area should be tested using schema version `0.1.0`, once the expected format is defined. |
| FORK-004 | Observe | Repository is fully public, publicly fetchable, hosted in the appropriate official fork, and released under the same applicable upstream open-source license terms. |
| SRC-001 | Observe | Patch basis classification vocabulary and minimum provider wording are present once defined by the working group. |
| REL-006 | Observe | Release has a backlog item, public request, sponsor record, or equivalent authorization record. |
| REL-007 | Observe | Producer signs an attestation linking artifact digest to source tag and release evidence, while preserving reproducible builds as the longer-term goal. |
| REL-008 | Observe | Build-security scan evidence identifies tooling, scope, results, and unresolved high-risk findings where ecosystem-appropriate scanning is available. |
| APP-001 | Observe | Feed and metadata support estate-wide automated discovery and application. |

## Output shape

The example below illustrates a partial CI result with only FORK-003 evaluated; the remaining blocking checks have not been tested, so the overall result is `not-tested`. Java implementations use the REL-003-JAVA release naming pattern.

```json
{
  "standard_pack": "OSERA-SP-0.1.0",
  "pack_checksum": "sha256:...",
  "registry_ref": "OSERA-SP-0.1.0",
  "repository": "finos-osera/patch-example",
  "release": "v1.2.3.1-osera-00001",
  "commit": "...",
  "artifact_digest": "sha256:...",
  "producer": "example-producer",
  "producer_accounts": {
    "registry": {
      "staging_account": "example-producer-upload",
      "github_users": ["example-maintainer"]
    },
    "observed": {
      "tag_actor": "example-maintainer",
      "upload_account": null
    }
  },
  "result": "not-tested",
  "standards": [
    { "standard": "FORK-003", "standard_version": "0.1.0", "status": "pass" }
  ],
  "checks": [
    {
      "standard": "FORK-003",
      "standard_version": "0.1.0",
      "requirement": "FORK-003.REQ-001",
      "check": "FORK-003.CHECK-001",
      "status": "pass",
      "expected": "tag v1.2.3+patch.baseline exists and resolves to the unpatched baseline source commit",
      "observed": "v1.2.3+patch.baseline resolves to commit ...",
      "evidence": [
        { "command": "git rev-parse --verify v1.2.3+patch.baseline^{commit}", "exit": 0, "output": "<baseline commit SHA>" }
      ]
    }
  ]
}
```

`checks` records each evaluated check by check ID and its associated requirement ID; `standards` summarizes the evaluated checks for each standard. `expected` states the rule with the actual values, `observed` describes what the repository showed, and `evidence` records the supporting commands and outputs. Resolving the baseline tag demonstrates that it points to a commit; evidence identifying that commit as the unpatched source state is also needed.

Result summaries must respect the targeted pack's check roles and severities. A failed blocking check prevents alignment. Advisory and observe-only findings remain visible but do not become blocking failures through the standard or overall summary. A blocking check marked `not-tested` or `manual-evidence-required` remains unresolved and cannot support an alignment claim until the required evaluation or review is completed. A `not-applicable` result needs an evidence-backed explanation permitted by the relevant standard; it must not silently waive a required check. A warning does not waive an unresolved blocking requirement. Only a complete evaluation satisfying all applicable blocking checks can support alignment.

`producer_accounts.registry` is copied from the matched registry entry at `registry_ref`; `producer_accounts.observed` records what the run and the gate saw. The CI result may leave `upload_account` as `null` without failing REL-004. The gate records the observed upload account in its verdict, alongside the CI evidence and its own artifact checks. Differences between registry account metadata and observed actors are recorded but do not block in 0.1.0.

The signed fitness-result contract and its verification behavior are tracked in [#57](https://github.com/finos-osera/remediation-standards/issues/57) for 0.2.0. This example does not add a blocking signature-verification requirement to 0.1.0.

## Proposed 0.2.0 release-file checks

The draft in [#78](https://github.com/finos-osera/remediation-standards/issues/78) revises [REL-005]({{ site.baseurl }}/standards/rel-005-artifact-publication-hygiene/), adds [REL-005-JAVA]({{ site.baseurl }}/standards/rel-005-java-artifact-publication/) for the Maven/Gradle/JVM ecosystem, and adds report binding to [REL-001]({{ site.baseurl }}/standards/rel-001-test-provenance/#test-report-digest-binding). These are proposed future blocking checks, not additions to the 0.1.0 tables above.

| Evaluation stage | Responsibility |
| --- | --- |
| Producer | Preserve required upstream file roles, build the patched companion files, record the completed test report's SHA-256 and evidence-version 0.2.0, then commit evidence and tag. |
| Fitness run | Validate evidence fields and source/test provenance; include the report identity and digest in signed coverage directly or through the digest of retained evidence-file bytes. |
| Publication gate | Verify upstream and required inventories, actual upload accounts, producer signatures and checksums; compare sources with the patched tag; verify module file references and actual test-report bytes; retain the final acceptance record. |
| Promotion | Publish only the verified required/recognized set; leave unknown extras staged with reasons. Missing or failed required files block the set. |

For JVM publications the effective checks are `REL-005-JAVA.CHECK-001`, inherited `REL-005.CHECK-002`, `REL-005.CHECK-003` and `REL-005.CHECK-004`, plus `REL-005-JAVA.CHECK-005` and `REL-005-JAVA.CHECK-006`. `REL-001.CHECK-003` separately checks report-byte binding and verified signature coverage, including inherited reports. A structural fitness pass alone cannot stand in for the gate's artifact checks.

Each released binary or metadata-only package must have a retained immutable record of the exact pack/checksum, individual standard and profile versions, effective checks/results, source identity, artifact digests and evidence used. Later reevaluation creates a separate record. Existing releases keep their original acceptance criteria; this draft requires no historical backfill.

The [evidence example and review cases]({{ site.baseurl }}/examples/release-sidecars/) describe the proposed contract and its failure cases. Catalog implementation names are contracts for tooling work, not evidence of implemented checks. Adoption depends on the signed-result verification contract in [#57](https://github.com/finos-osera/remediation-standards/issues/57), implementations in fitness/exchange tooling, and inclusion of the exact versions and effective checks in a later ratified pack. Full source-to-binary build attestation remains the separate REL-007 track.

## Build Level 3 observations

[REL-007 0.1.0]({{ site.baseurl }}/standards/rel-007-build-provenance-and-signed-attestation/) proposes SLSA v1.2 Build Level 3 for every OSERA release build. Keep the OSERA-SP-0.1.0 table above pinned to REL-007 0.0.1. Report pilot results separately with the proposed version, output identity, digest and reason for each outcome. A source fitness run cannot pass a check on an artifact that has yet to be built.

| Check | What a reviewer should be able to confirm |
| --- | --- |
| `REL-007.CHECK-001` | The release inventory accounts for every output. Each build, including a rebuild, has a signed statement covering the exact digest and source. |
| `REL-007.CHECK-002` | The statement references the release evidence bundle. Report missing recommended references separately from the L3 decision. |
| `REL-007.CHECK-003` | Verify the signature, digest, source, build definition and parameters. Record authenticated build time, promotion decision time and evidence that the signer and builder configuration had L3 approval at both times. Retain the policy version and log checkpoint. |
| `REL-007.CHECK-004` | Test offline verification against the staged bytes and proposed decision. After publication confirm that a recipient can retrieve the final record and bundle by digest, authenticate a refreshed status snapshot and repeat verification without network access. |

Record `fail` for absent required provenance, invalid signatures, mismatches or insufficient builder trust. Use `not-tested` when verification could not run and `manual-evidence-required` for unresolved origin or assessment evidence. Reserve `not-applicable` for a proven reuse with no new build, citing the applicable publication rule and evidence. A missing statement alone never establishes reuse.

Keep the original gate result when a recipient checks later. Record the new result, snapshot issue time, expiry and reason separately. An incomplete bundle, invalid proof or attempted rollback fails CHECK-004. When a local snapshot is too old, record current status as `not-tested` pending refresh. A known revocation at promotion fails CHECK-003. Use `manual-evidence-required` for an earlier claim under incident review or an unverified build time. None of these outcomes is a verified pass.

### Measuring the observe-only pilot

Agree a minimum duration, sample sizes and thresholds before starting. Report each producer, ecosystem and builder configuration separately. Count each release submission once, excluding duplicate retries and synthetic tests. Record the numerator and denominator for both rates. An empty denominator means insufficient evidence.

- **Coverage** is the percentage of all submitted in-scope built outputs that pass 001, 003 and 004. Include unsupported builds and missing evidence in the total. List verified copies separately and resolve unknown origins before concluding the pilot.
- **False-block rate** is the percentage of independently confirmed compliant release submissions that REL-007 would incorrectly withhold. Have a reviewer check the evidence against the policy in force at the decision. Resolve disputes before reporting a final rate.

Run the [review cases]({{ site.baseurl }}/examples/release-sidecars/#build-provenance-review-cases) separately and report any disagreement between gate and member. Record which outputs would prevent promotion without changing the actual pack verdict. A future blocking policy would require a pass for checks 001, 003 and 004 for every built output. Unresolved origins would also prevent promotion.

## Certification posture

For v0.1.0, the working group SHOULD use "OSERA-SP-0.1.0 aligned" only when a repository publishes the fitness result and all blocking checks pass. The working group SHOULD NOT use "certified" until it has agreed reviewer identity, evidence retention, revocation, dispute handling, and trademark or badge rules.

## Proposed JavaScript profile checks

REL-003-JAVASCRIPT remains an unratified naming Draft; REL-005-JAVASCRIPT and REL-009-JAVASCRIPT are initial Pre-Drafts. Their proposed blocking semantics are experimental, not additions to the ratified gate above.

Retain the exact source revision, parent/profile versions, effective checks and evidence for each experiment. Report these results separately from ratified-pack alignment. Unimplemented checks remain `not-tested`; missing evidence does not become a pass. The [PR review brief](https://github.com/finos-osera/remediation-standards/pull/99#issuecomment-6321428330) tracks implementation responsibilities and unresolved experiments on GitHub. Production enforcement and ratification require separate decisions recorded through the existing lifecycle.

## Proposed SRC-003 header evaluation

[SRC-003 0.2.0]({{ site.baseurl }}/standards/src-003-license-headers/) proposes a new attribution default for newly authored files; the 0.1.0 blocking table above retains the ratified rules. Record the target version explicitly. Verify file origin, established local header variants and notice preservation separately. A scanner finding no declaration does not prove an exemption. Unknown origin or an unresolved imported-header conflict remains `manual-evidence-required`; only an evidenced absence of local convention permits a not-applicable header comparison.

The [source-notice examples]({{ site.baseurl }}/examples/#source-license-notices) illustrate the proposal. Existing checker repairs for actual notice recognition, year normalization and local variants do not by themselves implement or ratify the new attribution rule.
