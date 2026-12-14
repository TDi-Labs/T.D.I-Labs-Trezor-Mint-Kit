# TREZOR MINT KIT — hardware-born Solana tokens

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

<img src="metadata/logo.png" width="75" alt="logo" />

**The first documented, mainnet-proven way to create a Solana Token-2022 token signed entirely by a Trezor.**
First token born via this protocol: Oct 15 2026 — mint `3e2PYneVBXTyemNiSQ5VVkuYM4bYNPxLqvWkKjA5zXAM` (Solscan-verifiable).

> **Claim scope (honest):** "first documented Trezor-signed creation" — NOT "first hardware-born
> token ever" (Ledger-signed creations long predate this). Full basis + citations:
> [tdi-true-digital/CLAIM-BASIS.md](https://github.com/TDI-true-digital-intelligence/tdi-true-digital/blob/main/CLAIM-BASIS.md).

## The entire fix, at a glance

![the two lines](proof/the-two-lines.png)

![verify it yourself](proof/verify-yourself.png)

The rest of this repo exists to make those two lines build, prove they're safe
(`patches/SHA256SUMS`), and document the ceremony around them.


## Why this kit exists

The stock `spl-token` binary (5.6.1) is built against `solana-remote-wallet 3.1.x`, a library version with the **Trezor code deleted**. Any `usb://trezor` path fails with `not a manufacturer`. Upstream ships no fix (the 4.x library that restored Trezor is incompatible with the CLI's dependency train). This kit grafts the Trezor module back in — no forks, no vendoring, reproducible.

## What's inside

```
trezor-mint-kit/
├── README.md ← this file
├── build.sh ← one-shot automated builder (bash + python3 only)
├── patches/
│ └── remote-wallet-trezor/ ← the graft: remote-wallet 4.0.0 source,
│ pubkey req relaxed to 3.x, version aligned 3.1.14
```

## Quick start

```bash
cd trezor-mint-kit
chmod +x build.sh
./build.sh
```

**New here? Follow the [15-minute picture guide](TUTORIAL.md) — every step, every check, screenshots for each.**

- Takes ~10 min (clone + rust toolchain + release build)
- Verifies itself: **fails loudly if the built binary has 0 Trezor symbols**
- Installs to `~/.cargo/bin/spl-token` and symlinks it over the solana install dir copy (old binary saved as `spl-token.old`)

Requirements: Ubuntu/Debian, `rustup`, `git`, `python3`, `strings` (binutils). Trezor not needed until mint time.

## No build? Grab the CI binary

Every push triggers a GitHub Actions build. Download the artifact
**`spl-token-trezor-linux-x86_64`** from the [Actions tab](https://github.com/TDI-true-digital-intelligence/T.D.I-Labs-Trezor-Mint-Kit/actions) —
same integrity gate, same verify step (the build fails if the Trezor symbol count is 0).

```bash
chmod +x spl-token
./spl-token --version
strings ./spl-token | grep -c -i trezor # must be > 0
```

Prefer building it yourself? That's the point — [TUTORIAL.md](TUTORIAL.md), 15 minutes.

## Mint ceremony (you action everything; keys never leave the device)

```bash
# 0. Plug Trezor T in, CLOSE Trezor Suite (it hogs the USB session)
# 1. Handshake proof (prints your Trezor's Solana address):
solana-keygen pubkey usb://trezor?key=0/0

# 2. Confirm your config (payer + mainnet):
solana config get # RPC: mainnet-beta · Keypair Path: usb://trezor?key=0/0

# 3. CREATE — no positional arg! The mint keypair is generated fresh;
# the Trezor (config payer) signs + pays rent (~0.05 SOL):
spl-token --program-2022 create-token \
  --enable-metadata \
  --decimals 6 \
  --transfer-fee-basis-points <BPS> \
  --transfer-fee-maximum-fee <MAX_FEE> # example: 100 bps = 1% fee on transfers

# 4. Name it (URI = your hosted metadata JSON):
spl-token initialize-metadata <MINT> <NAME> <SYMBOL> https://srv1537297.hstgr.cloud/tdi/token.json

# 5. Mint supply to the Trezor address:
spl-token mint <MINT> <SUPPLY>

# 6. Verify on solscan.io: supply = your amount · mint/freeze authority = Trezor address

# 7. Renounce (each confirmed on-device):
spl-token authorize <MINT> mint --disable
spl-token authorize <MINT> freeze --disable
# metadata update authority: disable via initialize-metadata update flow
# KEEP withdraw-withheld authority (fee collection) — move to Ledger later if desired
```

## Failure playbook (all hit live, all solved)

| Error | Meaning | Fix |
|---|---|---|
| `not a manufacturer` | Binary lacks Trezor code | Run `build.sh` |
| `BlockhashNotFound` | Device confirm took >60s; tx **may still have landed** | Check the mint account on RPC/Solscan BEFORE retrying |
| `account already in use` | A positional arg collided with an existing account | Don't pass a positional to `create-token`; payer comes from config |
| `protocol error: Unknown error` | Trezor Suite open / bridge hiccup | Close Suite, replug, retry `solana-keygen pubkey` |

## Phase C — name it, mint supply, verify (mainnet, Trezor signs)

> One step per command. Trezor confirms each on its screen. Mint: `3e2PYneVBXTyemNiSQ5VVkuYM4bYNPxLqvWkKjA5zXAM`

```bash
# C1. Name it (URI = your hosted metadata JSON — see metadata/token.json)
spl-token initialize-metadata 3e2PYneVBXTyemNiSQ5VVkuYM4bYNPxLqvWkKjA5zXAM "TDI" "TDI" https://srv1537297.hstgr.cloud/tdi/token.json

# C2. Mint the full supply to your Trezor address
# (CLI 5.6.1: the flag is --recipient-owner, and it comes BEFORE the mint address)
spl-token mint --recipient-owner DbJ5opgLXjpHkB4STqiJqJMvnVfhE8Pas4aKymzZPe7W 3e2PYneVBXTyemNiSQ5VVkuYM4bYNPxLqvWkKjA5zXAM 333333

# C3. Prove it (read-only, no signature)
spl-token supply 3e2PYneVBXTyemNiSQ5VVkuYM4bYNPxLqvWkKjA5zXAM
# expect: 333333
solana-keygen pubkey usb://trezor?key=0/0
# expect: DbJ5opgLXjpHkB4STqiJqJMvnVfhE8Pas4aKymzZPe7W
```

### Fee-cap note (audit finding, Oct 15)
On-chain `maximumFee` = 6,433,326,900,000,000 raw = **6,433,326.9 TDI** — the create command's
`--transfer-fee-maximum-fee` value was parsed as a UI amount and ×10^6 by decimals. Impact: none at
193 bps (the cap only binds above 3.33M TDI transferred in one tx — more than the entire supply),
fee charged is always exactly 1.93%. Fix if you want it exact, one Trezor-signed command:

```bash
spl-token set-transfer-fee 3e2PYneVBXTyemNiSQ5VVkuYM4bYNPxLqvWkKjA5zXAM 193 6433326900000000
```
(the raw-integer form — same numbers the RPC now shows — re-signs the cap at the on-chain truth).

## Provenance

- Upstream repo: `solana-program/token-2022` @ `7a23d8c3` (Oct 2026)
- Graft source: `solana-remote-wallet 4.0.0` (crates.io), trezor-client 0.1.5 linked
- Lockfile: upstream's own shipped lock minus the registry remote-wallet entry — everything else stays on the proven published set
- Build toolchain: Rust 1.93.0 (repo's pinned channel)
- Verification gate: `strings ~/.cargo/bin/spl-token | grep -c -i trezor` → **219** (stock: 0)

## Security notes

- Kit never touches seed words, keys, or signing — the Trezor screen is the only trust surface
- Build is fully offline-capable after the initial clone/crates fetch
- The graft only relaxes a version requirement (`solana-pubkey ~4.1.0 → 3.0.0`); no crypto code was modified. Audit diff: `diff -r patches/remote-wallet-trezor/src <(crates.io 4.0.0 sources)` — only `Cargo.toml` differs.

---
*Protocol by Lord of Bits + ECHO Ultra - Master Control — Oct 15 2026.*



## The exact two changes

The entire fix is two version strings in one `Cargo.toml` (the graft copy of
`solana-remote-wallet 4.0.0` — the Trezor-capable release the stock CLI can't reach):

| Line | Upstream 4.0.0 | This kit | Why |
|---|---|---|---|
| package version | `version = "4.0.0"` | `version = "3.1.14"` | the CLI requires `^3.1` — the patch only applies at 3.1.x |
| dependency `solana-pubkey` | `version = "~4.1.0"` | `version = "3.0.0"` | relax to coexist with the CLI's pinned 3.x dependency train |

Nothing else. All Rust source under `patches/remote-wallet-trezor/src/` is byte-identical to
crates.io 4.0.0 — enforced at build time by `patches/SHA256SUMS`.

The mechanism (done by `build.sh`, not by hand):

1. splice the `solana-remote-wallet` entry out of the upstream `Cargo.lock` (so cargo re-resolves it)
2. add to the workspace `Cargo.toml`:
   ```toml
   [patch.crates-io]
   solana-remote-wallet = { path = "remote-wallet-trezor" }
   ```

Verify the diff yourself:

```bash
# 1. sources identical to upstream?
cd trezor-mint-kit && sha256sum -c patches/SHA256SUMS

# 2. the only Cargo.toml differences (expect exactly the two lines above):
curl -sL https://crates.io/api/v1/crates/solana-remote-wallet/4.0.0/download -o rw.crate
tar xzf rw.crate
diff solana-remote-wallet-4.0.0/Cargo.toml patches/remote-wallet-trezor/Cargo.toml

# 3. the binary actually changed:
strings ~/.cargo/bin/spl-token | grep -c -i trezor   # >0 (we get 219; stock = 0)
```

*Upstream maintainers: everything needed to restore Trezor support in the stock CLI is the
dep-train above — the 4.x wallet crate is source-compatible with the CLI once the version
requirements are aligned. A proper fix would move the CLI to the 4.x train or backport
`trezor.rs` to 3.1.x. This kit exists until then.*

## Credits & licenses

Built on the shoulders of the Solana ecosystem — we gratefully use their software:

- **Anza + Solana Labs + solana-program contributors** — the `spl-token` CLI, Token-2022 program,
  and `solana-remote-wallet` library (Apache-2.0). The graft in `patches/` redistributes their
  code under the same license — see [NOTICE](NOTICE) for exact changes.
- **Trezor / Satoshilabs** — the hardware this whole protocol exists for; `trezor-client` (MIT).
- **The Rust + crates.io ecosystem** — the toolchain that made the rebuild possible.

This kit's own scripts (build.sh, test-runbook.sh, docs) are MIT — do what you like.


---

## License

The Trezor Mint Kit (build scripts, documentation, tutorial, hosting config) is released under the
[MIT License](LICENSE). Copyright (c) 2026 Robert Shields Jr. McDougall.

Redistributed and built-upon components keep their own licenses and attribution — see [NOTICE](NOTICE):
- `patches/remote-wallet-trezor/` — `solana-remote-wallet` 4.0.0 (Apache-2.0, Solana maintainers)
- `trezor-client` (MIT), `spl-token-cli` / Token-2022 (Apache-2.0), Solana Agave CLI

## Trademark notice

"Trezor" is a trademark of SatoshiLabs. This project is an independent tool and is
**not affiliated with, endorsed by, or sponsored by SatoshiLabs**. "Solana" is a trademark
of the Solana Foundation; this project is not affiliated with the Solana Foundation.

## AI-assistance disclosure

This kit was built with AI assistance (agentic coding — Echo ULTRA / Master Control, a True Digital
Intelligence partner). All code and instructions are reviewed and tested by the human maintainer
before release. Issues are the maintainer's responsibility — please use the GitHub issue tracker.

## Privacy

The kit runs entirely on your machine. It collects nothing, phones home nowhere, and never sees
your keys — signing happens on your Trezor hardware wallet.

## Not financial advice

This kit creates tokens at your direction. Token creation may have legal and tax consequences in
your jurisdiction (including Australia). You are solely responsible for compliance. Nothing here
is financial or legal advice.


---

## Legal

**Owner.** T.D.I Labs (tdilabs.net) is the trading name of Robert Shields McDougall, sole trader, ABN 42 828 507 628, NSW, Australia. Contact: agenticdev@tdilabs.net.

**Copyright and what you may copy.** Unless a file in this repository says otherwise in writing, everything in this repository is © Robert Shields McDougall / T.D.I Labs and is protected by the *Copyright Act 1968* (Cth). You may read it, link to it, share the link, and copy the **ideas and design rules** it describes into your own projects. You may **not** copy our text, screenshots, images, logos or files wholesale, republish a repository as your own, or present our work as yours. "T.D.I Labs", "T.D.I Lab's Agentic OS", "THE GRID" and our logos are our trade marks (*Trade Marks Act 1995* (Cth)).

**No warranty.** Everything here is provided "as is", for information and showcase. To the extent permitted by the Australian Consumer Law, all other warranties are excluded; nothing here excludes any right you have under the Australian Consumer Law that cannot be excluded. "ADHD friendly" is a design statement, not a medical or accessibility-compliance claim.

**Affiliate links (sponsored).** Some squares on tdilabs.net are paid promotions. We are an affiliate of **Genspark** (Genspark AI / GenTeam) and **Meshy** (Meshy AI / conversational 3D creation), both via Impact.com, and of other programs we may join. If you click one of those squares and then buy from the brand, **we may earn a commission — it does not change what you pay**. Every affiliate square is marked "sponsored" / "AFFILIATE PARTNER" and its link is tagged `rel="sponsored"`. A commission never buys a positive statement. The brand, not us, sells to you; the brand's own terms, refunds and support apply.

**Third-party links.** Links to GitHub, LinkedIn, Instagram, X, WhatsApp, Telegram and the affiliate brands are not endorsements. We are not responsible for those sites' content, security or privacy practices.

**Your data.** An affiliate click tells Impact.com and the brand that you came from tdilabs.net (referring page, click id, IP, and a sale record if you buy). We are never told your name or email. Full details: [Privacy Policy](https://tdilabs.net/privacy).

**Full terms:** [tdilabs.net/terms](https://tdilabs.net/terms) · **Privacy:** [tdilabs.net/privacy](https://tdilabs.net/privacy)
