---
title: Python Resolver Evidence
permalink: /research/python-ecosystem/
---

This informative note records the resolver evidence behind the Python [naming]({{ site.baseurl }}/standards/rel-003-python-patch-version-naming/) and [adoption]({{ site.baseurl }}/standards/rel-009-python-coordinated-adoption/) specifications. It does not define additional requirements.

## Tested behavior and specification consequences

The [resolver test suite and reported results](https://github.com/moderneinc/osera-versioning-standard/tree/b164b3329a5a107b8120dbed22fb9a9656adba5b) exercise synthetic packages on mock mirror/patch indexes with pip 26.3, uv 0.13.9, pip-tools 7.7.0 and Poetry 2.5.2. These are configuration-specific observations, not universal guarantees. The suite includes deliberately failing desired-outcome assertions; its source must not be read as an all-passing conformance report.

| Observation | Specification consequence |
| --- | --- |
| Public equality pins admit local releases; a newly introduced public postrelease does not satisfy the same pin | Append the remediation counter in the local label and preserve the upstream public version |
| Epoch and postrelease baselines resolve with local suffixes; existing local-label pins do not admit an extended label | Preserve the full baseline and explicitly update incompatible local-label pins |
| Separate indexes expose different candidate sets under different resolver policies | Use a controlled combined index by default; require evidence for alternative routing |
| Compatible ranges can choose a competing local label or fall back to the vulnerable baseline | Bind exact approved releases to origins/digests and fail unavailable-remediation controls |
| Plain re-locks and lock checks can retain an older release | Explicitly update targeted lock selections and verify installed artifacts |
| Hash-pinned inputs can retain old bytes even when a patch is available | Regenerate hashes for the selected release and test repeatable installation |
| Constraints cannot replace incompatible requirements; some tools can ignore unsupported requirement syntax | Require explicit reviewed dependency changes and reject silently ignored requirements |
| Release-age policies can exclude a newly published remediation | Retain policy settings and report unavailable remediation rather than claiming success |

Reproducible source cases: [baseline identity](https://github.com/moderneinc/osera-versioning-standard/blob/b164b3329a5a107b8120dbed22fb9a9656adba5b/src/test/java/org/finos/osera/python/PythonBaselineTest.java), [index layouts](https://github.com/moderneinc/osera-versioning-standard/blob/b164b3329a5a107b8120dbed22fb9a9656adba5b/src/test/java/org/finos/osera/python/IndexLayout.java), [locks and hashes](https://github.com/moderneinc/osera-versioning-standard/blob/b164b3329a5a107b8120dbed22fb9a9656adba5b/src/test/java/org/finos/osera/python/PythonLockTest.java), and [competing releases](https://github.com/moderneinc/osera-versioning-standard/blob/b164b3329a5a107b8120dbed22fb9a9656adba5b/src/test/java/org/finos/osera/python/PythonCrossProducerTest.java). The pinned [resolver report](https://github.com/moderneinc/osera-versioning-standard/blob/b164b3329a5a107b8120dbed22fb9a9656adba5b/docs/manual/02-dynamic-versions.md#python) distinguishes observed failures from intended outcomes.

## Local regression fixtures and limits

Run `python3 tools/check_python_naming.py --uv` from the repository root for isolated, offline synthetic-wheel installation fixtures; omit `--uv` for pip alone. The JSON output records tool versions, commands, expectations and observed installed metadata. This exercises pip and the `uv pip` interface, not project lock workflows.

Neither these fixtures nor the external resolver experiments establish native-wheel/ABI coverage, real member-package compatibility, production index operation, producer authorization, signatures or end-to-end evidence retrieval. Those remain required evidence for the supported deployment, as specified by the publication and adoption profiles.
