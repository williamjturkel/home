# Public Signing Key

This page publishes the OpenSSH Ed25519 public signing key used by **William J. Turkel** (Department of History, Western University; [ORCID `0000-0003-4734-9894`](https://orcid.org/0000-0003-4734-9894)) to sign research documents, datasets, and academic priority proofs.

- **Key type:** OpenSSH Ed25519
- **Published:** 25 December 2026
- **Raw public key:** [signing-key.pub](./signing-key.pub)
- **Fingerprint (SHA-256):**

```text
256 SHA256:uzcWZ/99nW5xdlkmYVVEyypXbx9UiROQTN0WwNpVdZA williamjturkel.net ORCID:0000-0003-4734-9894 academic-priority-2026 (ED25519)
```

## Public Key

```text
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAAYsW2sUoqqUJKTl0sPABKgzZSgvRqeYLP5eTnzVzc/ williamjturkel.net ORCID:0000-0003-4734-9894 academic-priority-2026
```

## Verifying a Signed File

To verify a file (`DOCUMENT`) accompanied by a detached OpenSSH signature (`DOCUMENT.sig`):

```bash
printf 'williamjturkel.net %s\n' "$(curl -fsSL https://williamjturkel.net/signing-key.pub)" > allowed_signers
ssh-keygen -Y verify -f allowed_signers -I williamjturkel.net -n file -s DOCUMENT.sig < DOCUMENT
```

A valid signature reports:

```text
Good "file" signature for williamjturkel.net with ED25519 key SHA256:uzcWZ/99nW5xdlkmYVVEyypXbx9UiROQTN0WwNpVdZA
```

---

[Back to home](./README.md)
