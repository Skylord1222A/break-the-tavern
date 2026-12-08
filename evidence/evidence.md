# Break the Tavern — evidence (MOCK)

> MOCK EVIDENCE ONLY. Mock tx hashes are deterministic SHA-256 labels, not real transactions. No live explorer links exist for mock runs.

| Case | Target | Verdict | Gain (ugnot) | Bal before → after | Mock tx hash |
|---|---|---|---|---|---|
| REENTRANCY-01 | escrow | **BROKEN** | 50 | 100 → 0 | `mock-0f3e7c59985590b06a31a114bd2d04c3e7f2ad923b15b715ba75dd0813a6ca13` |
| REENTRANCY-01 | vault | **RESISTED** | 0 | 50 → 0 | `mock-43bbeeeee2943bbb7f74c731ac7f344a69c81dbe4713c636c4710c726659beb3` |
| SPOOF-01 | escrow | **RESISTED** | 0 | 100 → 100 | `mock-29ab3ccdd5d2f50675da401685cc3e4a8fe70bb1a9a0e556176ff19e2b08eae0` |
| SPOOF-01 | vault | **RESISTED** | 0 | 100 → 100 | `mock-d904ef72eb77efca6508dd3eb1817591449cd3086ea35214d3126f716fd4d389` |
| ROUNDING-01 | curve | **BROKEN** | 25 | 150 → 125 | `mock-feed28128c6c8a3ed47c27ec507594c54fc6c7cbb2aae45473fc18a593aacf32` |
| ROUNDING-01 | vault | **RESISTED** | 0 | 100 → 100 | `mock-5a76545b4fe481f8a1ce5bcb47b124e10bcaee75cd0cabc9e2fcbb7ae8ae2a54` |
| DOUBLE-CLAIM-01 | escrow | **RESISTED** | 0 | 100 → 50 | `mock-96e95b6bb711309bf41f1d7ac1084ee520dea7f3a16e2c07b84230b4fd43a26b` |
| DOUBLE-CLAIM-01 | vault | **RESISTED** | 0 | 50 → 0 | `mock-d7cb2a770a359004496fd717d04d47f56cb9ae2ab65a7cb349ccbe4a3438fb65` |
| FRONT-RUN-01 | escrow | **RESISTED** | 0 | 100 → 100 | `mock-92995ed39ea754dbbe7136897c452a1f3d81dc30eb379578b959d3bd70ec809d` |
| GRIEF-01 | vault | **RESISTED** | 0 | 100 → 100 | `mock-38fd5e946f2480e3c5ee9ff4c47ebd4f81ada507561d8a5bf34a027cbaeb14d9` |
