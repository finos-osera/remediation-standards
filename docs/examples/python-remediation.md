---
title: Python Remediation Example
permalink: /examples/python-remediation/
---

This illustrative example accompanies the Python naming, publication and adoption specifications. Package names, repositories and artifacts below are placeholders, not published OSERA releases.

## Identity and distribution files

| Field | Illustrative value |
| --- | --- |
| Normalized distribution | `example-lib` |
| Import package | `examplelib` |
| Upstream source repository | `https://github.com/example/example-library` |
| OSERA source fork | `https://github.com/finos-osera/patch-example-library` |
| Baseline version | `1.4.1` |
| Patched version | `1.4.1+osera.1` |
| Release tag | `v1.4.1+osera.1` |
| Python purl | `pkg:pypi/example-lib@1.4.1%2Bosera.1` |
| Wheel | `example_lib-1.4.1+osera.1-py3-none-any.whl` |
| Sdist, if upstream publishes it | `example_lib-1.4.1+osera.1.tar.gz` |

The fork name follows the source repository, not a guessed import or distribution spelling. The purl contains no publisher namespace. The evidence set separately records the configured approved index and download origins, filename, byte size and calculated SHA-256 for every artifact. Wheel and sdist hashes will differ. An `osera-` prefix would rename the distribution; adding `osera` to imports would change its interface.

## Coordinated adoption

Suppose the application installs a parent distribution whose dependency is `example-lib==1.4.1`. A provider-maintained constraints file can select the local release:

```text
# Illustrative constraints.txt
example-lib==1.4.1+osera.1
```

The supported procedure must configure the approved artifact source, apply the constraint alongside the application's requirements, update any controlling lockfile or hashed installation inputs, and verify the downloaded wheel and installed metadata. A constraint alone neither installs a package nor overrides an incompatible declaration. If the parent instead requires `example-lib===1.4.1`, the constraint cannot resolve it; use a compatible parent release or an explicitly reviewed dependency change with compatibility tests. A resolver silently dropping the requirement must fail validation.

An upstream local-label pin such as `example-lib==1.4.1+cpu` must be changed to `example-lib==1.4.1+cpu.osera.1` for that baseline. Preserve the `cpu` variant rather than replacing it.

Use a controlled index that exposes the approved upstream and patched candidates together. Refresh a controlling lock with the supported package-update operation, then verify the exact selected release, origin and digest. A successful lock check or a range such as `~=1.4.1` is insufficient: it may retain the vulnerable baseline or select a competing release. Test that an unavailable patch fails adoption, including when a release-age policy hides it.

For repeatability, retain the complete resolved dependency set and hashes appropriate to the supported environment. Reinstall with the tool's frozen-lock or hash-enforced workflow, then compare the installed identities and bytes with the selected set. Do not promote the synthetic experiment to evidence for an untested member package.

## Gate review cases

| Observation | Proposed verdict |
| --- | --- |
| Name/version match, download origin not approved | Fail identity/adoption binding |
| Correct patched wheel but stale lock keeps upstream wheel | Fail REL-009.CHECK-006 |
| Baseline publishes native wheels but patched release provides only sdist | Fail REL-005-PYTHON.CHECK-001 |
| Shared namespace contributor disappears after install | Fail REL-005-PYTHON.CHECK-007 |
| Wheel digest and signature verify, but test-report digest is missing | Required REL-001 evidence remains unresolved |
| Publishing attestation present without source build provenance | No claim of source-to-binary proof; preserve REL-007 observe status |
| Sigstore identity supplied instead of mandatory REL-004 registry fields | No waiver; producer trust-model revision must be reviewed separately |

See [naming]({{ site.baseurl }}/standards/rel-003-python-patch-version-naming/), [publication]({{ site.baseurl }}/standards/rel-005-python-artifact-publication/), [adoption]({{ site.baseurl }}/standards/rel-009-python-coordinated-adoption/) and the [resolver evidence]({{ site.baseurl }}/research/python-ecosystem/). Existing pack membership and historical definitions are unchanged.
