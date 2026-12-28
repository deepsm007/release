# Rotate CI Pull Secrets

CI jobs use registry pull secrets so installer and test pods can pull from
`registry.redhat.io`, `cloud.openshift.com`, `quay.io`, and
`registry.connect.redhat.com`. Those secrets are sourced from Vault and
synced by `periodic-ci-secret-bootstrap`.

## When to rotate

Rotate when:

- The Red Hat console / OCM token for the CI pull-secret account expires or is
  revoked.
- Ownership of the account changes (for example switching which Red Hat
  account owns the token).
- Pull failures point at unauthorized / rate-limited registry access for the
  shared CI pull secrets.

## Prerequisites

- Access to [Vault](https://vault.ci.openshift.org/) for the `dptp/` path.
- Bitwarden credentials for the Red Hat console account used by CI (ask a
  teammate in `#forum-testplatform` if you do not have them).
- If the Red Hat account itself changes, notify the OCM team so they can grant
  higher / unlimited rate limits for the new user. The
  `#service-development` / `#service-development-b` channels are the OCM
  contact points.

## Procedure

1. Sign in to the [OpenShift Local tokens page](https://console.redhat.com/openshift/create/local)
   with the CI account from Bitwarden and create a fresh pull secret / token.

2. Update the token (and email / username fields if the account changed) in
   each of these Vault items:

   - https://vault.ci.openshift.org/ui/vault/secrets/kv/show/dptp/registry.redhat.io-pull-secret
   - https://vault.ci.openshift.org/ui/vault/secrets/kv/show/dptp/cloud.openshift.com-pull-secret
   - https://vault.ci.openshift.org/ui/vault/secrets/kv/show/dptp/quay.io-pull-secret
   - https://vault.ci.openshift.org/ui/vault/secrets/kv/show/dptp/registry.connect.redhat.com-pull-secret

3. Wait for the next successful run of
   `periodic-ci-secret-bootstrap`, or trigger it:

   ```console
   make job JOB=periodic-ci-secret-bootstrap
   ```

4. Spot-check that a recent e2e install job can pull from the registries above
   (no auth failures in the installer / cluster-bot / multi-stage pull steps).

## Notes

- Do not commit pull-secret contents into the release repository.
- Prefer rotating the token in place for the existing account. Changing the
  owning user requires the OCM rate-limit step above in addition to the Vault
  updates.
