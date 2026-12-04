---
schema-version: 0.1.0
sequence: 130
standard_id: SRC-003
title: License Headers for New Files
summary: Newly authored files follow local license conventions without copied copyright attribution; existing upstream notices are preserved.
doc-status: Pre-Draft
standard-version: 0.2.0
candidate-pack: Not assigned
ratified-in: Not ratified
ratified-date: Not ratified
fitness-role: Proposed blocking check
type: SRC
category: Source Changes
applies-to:
- Patch providers
requirements:
- id: SRC-003.REQ-001
  level: MUST
  text: Newly authored source or test files must follow the determinable local license-header convention, omitting copyright attribution by default; existing upstream notices must be preserved in modified or imported files, and file origin and any required attribution exception must be evidenced.
  checkability: partially-automated
  checks:
  - id: SRC-003.CHECK-001
    title: File origin, local license convention and notice preservation are evidenced
    type: source
    severity: blocking
    implementation: osera-fitness.src003.license_headers
    evidence:
    - new_files
    - file_origin_classification
    - upstream_source_references
    - local_reference_files
    - license_header_check
    - notice_preservation_diff
    - attribution_exception_rationale
    - not_applicable_rationale
---

## Scope and status

Version 0.2.0 proposes revised header evaluation. It is not included in a ratified pack. OSERA-SP-0.1.0 remains pinned to SRC-003 0.1.0 and its original comparison rules. A checker targeting that pack must not silently adopt this revision's new attribution default.

## Requirement

For each newly added source or test file, the provider MUST distinguish newly authored content from content imported or derived from upstream. A Git addition alone does not establish authorship. Record the baseline/patch comparison and upstream commit and path for imported content; uncertain origin requires manual evidence and cannot pass automatically.

Newly authored files MUST retain the applicable local license-header text when a convention is determinable. They SHOULD omit copyright attribution lines by default. Providers MUST NOT copy an upstream holder's attribution merely to match a neighboring file, or invent a FINOS/community attribution. Where the applicable license or an explicit project requirement requires attribution, retain it and record the supporting requirement and correct attribution. This default does not waive notice-preservation obligations.

Modified upstream files and imported or derived content MUST preserve their existing applicable license and copyright notices. The omission default applies only to newly authored content; it does not authorize deleting notices from a file because it is new to the patch branch.

## Local convention evaluation

Use existing same-type files in the same module and source/test category as references, beginning with the nearest file and checking established local variants before declaring a mismatch. Record all reference paths and the accepted variant. Respect separate source/test conventions.

Distinguish licensing or copyright notices from ordinary comments: a DTD instruction to maintain a test is not evidence of a license-header convention. A copyright notice alone does not identify license terms. Normalize whitespace and copyright years, including year ranges and `present`. For newly authored files, compare the required license text independently of the copyright attribution line. For imported or modified files, verify notice preservation separately; normalization MUST NOT conceal removed notices or replacement license terms.

Return `not-applicable` for the local-header comparison only when the inspected module/file family has no determinable convention, with the inspected scope and rationale. This does not establish a license, waive existing notices, or convert uncertain file origin into a pass. Failure to detect a license with a scanner is not sufficient evidence for an exemption.

## Imported-file boundary

An unchanged import matching an established local variant can satisfy the header comparison while preserving its original notices. If an import differs from every established variant, or lacks a header where the local convention requires one, report `manual-evidence-required`; do not strip notices or fabricate attribution to force a match. This revision does not introduce a general upstream-import exemption or allow path-scoped repository metadata to replace the local header requirement.

## Evidence and review cases

The result MUST identify file origin, baseline/patch revisions, reference paths and headers, normalization, accepted variant and notice-preservation diff. Record exceptions, uncertainty and not-applicable rationale per file. A removed required license notice or unsupported license substitution fails CHECK-001.

| Case | Expected result under 0.2.0 |
| --- | --- |
| Newly authored test has local license text without a copyright line | Pass when origin and convention are evidenced |
| Newly authored file copies the neighbor's upstream attribution solely to match | Fail; attribution must not be fabricated |
| Explicit project/license obligation requires attribution | Preserve required attribution and record the exception evidence |
| Imported file matches another established same-type local variant | Accept the variant and preserve original notices |
| Only copyright years or whitespace differ | Normalize comparison; retain original notice bytes in imported content |
| DTD reference comment is only a test-maintenance instruction | Do not treat it as a license header; record inspected scope |
| Imported header removed to match the omission default | Fail notice preservation |
| Imported file has no header but the local convention requires one | Manual evidence required; no automatic exemption |
| License changed to an unsupported alternative | Fail |
| Local convention absent but file origin is unknown | Origin remains unresolved; no overall pass |

## Versioning

0.1.0 remains the historical ratified definition. The 0.2.0 proposal distinguishes license text from attribution, records local variants and file origin, and preserves existing notices. No existing release is reevaluated automatically. See the [fitness guidance]({{ site.baseurl }}/fitness/#proposed-src-003-header-evaluation).
