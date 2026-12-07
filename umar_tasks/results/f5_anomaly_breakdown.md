# Break-down of the jobs missed at reduced times but met at exact times (mechanism runs, E4a)

Scenarios with such a job: 108; anomalous jobs: 414.

| job | when | jobs |
|---|---|---|
| other task | n/a | 39 |
| target | after commit | 374 |
| target | before commit or no commit | 1 |

- in a window that breaks that task's contract at reduced times: 198 jobs
- no contract broken around it: 216 jobs

- scenarios analysed: 108
- reduced run has more contract-violating windows than exact run: 40
- reduced run has fewer: 43
- equal number: 25
- at least one anomalous job lies near a contract violation: 63

Contract of other tasks = the contract they met in the plain exact run (k = 6); target: old before the commit, new after. 'Near' means a violating window ends within the next max(k, k', 6) jobs.
