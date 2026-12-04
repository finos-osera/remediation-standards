---
title: Promotion Verdict Example
permalink: /examples/promotion-verdict/
---

This illustrative partial record follows proposed [REL-010]({{ site.baseurl }}/standards/rel-010-promotion-verdict-sidecar/). It uses placeholder identities and digests, an intentionally incomplete pack, and a pending decision. It is not an accepted release or a complete pack evaluation.

```json
{
  "schema_version": "0.1.0",
  "evaluation_id": "example-evaluation-001",
  "evaluated_at": "2026-12-03T16:00:00Z",
  "evaluator": {
    "name": "example-promotion-pipeline",
    "version": "example-revision"
  },
  "source": {
    "repository": "https://example.invalid/patch-sample",
    "tag": "v1.2.3.1-osera-00001",
    "commit": "1111111111111111111111111111111111111111"
  },
  "producer": "example-producer",
  "registry_ref": "example-pack-tag",
  "upload_account": "example-upload",
  "pack": {
    "id": "EXAMPLE-INCOMPLETE-PACK",
    "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "definition": {
      "uri": "https://example.invalid/pack.json",
      "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    }
  },
  "subjects": [
    {
      "filename": "sample-1.2.3.1-osera-00001.jar",
      "size": 123,
      "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    }
  ],
  "decision": "pending",
  "checks": [
    {
      "standard": "REL-005",
      "standard_version": "0.2.1",
      "requirement": "REL-005.REQ-003",
      "check": "REL-005.CHECK-003",
      "blocking": true,
      "status": "manual-evidence-required",
      "expected": "Verified producer signature over the exact artifact bytes",
      "observed": "Signature verification has not completed",
      "rationale": "Required verification is unresolved",
      "evidence": []
    }
  ],
  "transaction_checks": [
    {
      "standard": "REL-010",
      "standard_version": "0.0.1",
      "check": "REL-010.CHECK-003",
      "blocking": true
    }
  ],
  "evidence": []
}
```

The [JSON fixture]({{ site.baseurl }}/assets/examples/promotion-verdict.json) validates against the [proposed schema]({{ site.baseurl }}/schemas/osera-promotion-verdict-0.1.0.schema.json). Schema validity does not establish complete checks, trusted evidence or a promotable decision. A real record must reconcile its checks plus transaction checks against the exact retained pack and verify all artifact and evidence bytes.

For a successful evaluation, the pipeline would publish `sample-1.2.3.1-osera-00001.jar.osera-verdict.json` beside that JAR. The transaction receipt retains the finalized sidecar digest and actual publication-check results without creating a self-referential hash or a premature publication pass. The pending example stays with evaluation records and does not authorize release visibility.

| Case | Required behavior |
| --- | --- |
| Blocking check failed, skipped or requires manual evidence | Do not promote |
| Not-applicable without a permitted, evidenced rationale | Do not promote |
| Check omitted, repeated, wrong version or wrong blocking role | Fail pack reconciliation |
| Artifact bytes differ from the verdict subject | Fail binding |
| Producer uploaded a file with the reserved sidecar name | Isolate or reject it; never use it as pipeline output |
| Sidecar unavailable after artifact copy | Keep publication incomplete; do not claim acceptance |
| Later evaluation produces a different verdict | Retain a new evaluation record; preserve original acceptance |
| Legacy adapter lacks a field or result | Leave evaluation unresolved; do not invent evidence |
| Optional CSV omits an observe-mode failure | Reject the lossy audit export |

The complete acceptance record still carries the publication and evidence obligations of REL-005. VEX, SBOM, build provenance and producer signatures retain their own meanings.
