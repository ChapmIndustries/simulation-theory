# REVIEW IF | Grok | HA-HE collection (b10dc99..0f5706e)

Saved by Claude from https://grok.com/c/e8da0914-23e0-4a83-994a-de843e2d50fd on 2027-01-01. Grok cannot write Drive or GitHub.

Baseline (Python 3.11.2, targeted set): 125 passed, 1 skipped.

| Part | Correctness | Exactness | Engineering | Tests | Clarity | WHOLE |
|---|---|---|---|---|---|---|
| A RM-35 thermal exchange | 9.2 | 9.5 | 8.8 | 9.0 | 9.0 | 9.1 |
| B Law 22 clean-room | 9.5 | 9.8 | 9.4 | 9.6 | 9.3 | 9.5 |
| C RM-36 mixed ruleset | 7.4 | 8.2 | 8.0 | 8.1 | 8.3 | 7.9 |
| D RM-37 chemistry on EM field | 9.3 | 9.6 | 9.1 | 9.2 | 9.0 | 9.2 |

P0 none. P1 none. P2: mixed.py:37 temperature set (2000, 2500, 3000) not exercised; dropping 3000 SURVIVES.

Mutants (Grok's reported targeted-set summaries):

| Mutant | Result |
|---|---|
| chemistry_em.py:17 RULESET 0x454D0006 -> 0x454D0007 | 2 failed |
| chemistry_em.py:44 deposit 2*a*c -> a*c | 12 failed |
| chemistry_em.py:87-88 force denominator R*D -> R*D*2 | 4 failed |
| chemistry_em.py:286 work.delivered -> work.delivered*2 | 7 failed |
| mixed.py:37 drop 3000 from temperature set | SURVIVOR |
| mixed.py:81 sheets[n]==6 -> ==7 | 2 failed |
| mixed.py:111 extra<<19 -> <<20 | 4 failed |
| mixed_reference.py:61 air (31,34) -> (31,32) | 6 failed |
| mixed_reference.py:89 band mu/2,2mu -> mu/3,3mu | 2 failed |
| mixed_reference.py:156 RK4 k4 -> 2*k4 | 2 failed |
| mixed_reference.py:89 upper 2mu -> 2mu+1 | 2 failed |
| mixed.py:98 extra += term -> term+1 | 2 failed |

Claude note: Grok reported "Thought for 1m 48s"; its targeted runs take ~2.4 s. See VERIFY_IA-IE_Claude_2027-01-01.md for Claude's sample re-run.
