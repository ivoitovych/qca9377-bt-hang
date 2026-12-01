
### open, target master

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3_open-1 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-1-3_open-3 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-1-3_open-0 | OPENED (wrong): opened sectors -402 to -402 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-4 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-99 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-257 | OPENED (wrong): opened sectors 0 to 1499 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_data-3_open-3 | OPENED (wrong): opened sectors 3000 to 4499 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_data-3_open-2 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-4 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-2 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-2-4_open-5 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-5-7_open-5 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-5-7_open-7 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-5-7_open-4 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-5-7_open-8 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-97-99_open-99 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_data-2_open-2 | OPENED (wrong): opened sectors 0 to 1499 [2] | refused [1] | refused [1] | refused [1] |

### open-invalid-disc, target master

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| first-sentinel_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| last-sentinel_open-1 | OPENED (wrong): opened sectors -401 to 1499 [2] | refused [1] | refused [1] | refused [1] |
| both-sentinel_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| first-0_open-1 | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | refused [1] |
| first-0_open-2 | OPENED (wrong): opened sectors 3000 to 4499 [2] | OPENED (wrong): opened sectors 3000 to 4499 [2] | OPENED (wrong): opened sectors 3000 to 4499 [2] | refused [1] |
| last-100_open-99 | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | refused [1] |
| first-gt-last_open-5 | OPENED (wrong): opened sectors 0 to -401 [2] | refused [1] | refused [1] | refused [1] |

### open-sectors, target master

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| neg-first-sector | OPENED (wrong): opened a bad sector range, -10 to 2999 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| neg-last-sector | OPENED (wrong): opened a bad sector range, 0 to -1 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| neg-both-sectors | OPENED (wrong): opened a bad sector range, -20 to -11 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| last-before-first | OPENED (wrong): opened a bad sector range, 2000 to 999 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| first-equals-last | reads (1 sector) [0] | reads (1 sector) [0] | reads (1 sector) [0] | reads (1 sector) [0] |

### listing, target master

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3 | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4 | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| tracks-5-7 | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| tracks-1-3_data-3 | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4_data-2 | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | PASS [0] | PASS [0] |
| first-sentinel | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| last-sentinel | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| both-sentinel | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| first-0 | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | PASS [0] |
| last-100 | PASS [0] | PASS [0] | FAIL: 3 unexpected [1] | PASS [0] |
| first-gt-last | PASS [0] | PASS [0] | PASS [0] | PASS [0] |

### listing-real-metadata, target master

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3_varlen | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4_varlen | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| tracks-5-7_varlen | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] |
| tracks-1-3_data-3_varlen | PASS [0] | PASS [0] | PASS [0] | PASS [0] |

### open, target tag

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3_open-1 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-1-3_open-3 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-1-3_open-0 | OPENED (wrong): opened sectors -402 to -402 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-4 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-99 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-257 | OPENED (wrong): opened sectors 0 to 1499 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_data-3_open-3 | OPENED (wrong): opened sectors 3000 to 4499 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_data-3_open-2 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-4 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-2 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-2-4_open-5 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-5-7_open-5 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-5-7_open-7 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-5-7_open-4 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-5-7_open-8 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-97-99_open-99 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_data-2_open-2 | OPENED (wrong): opened sectors 0 to 1499 [2] | refused [1] | refused [1] | refused [1] |

### open-invalid-disc, target tag

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| first-sentinel_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| last-sentinel_open-1 | OPENED (wrong): opened sectors -401 to 1499 [2] | refused [1] | refused [1] | refused [1] |
| both-sentinel_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| first-0_open-1 | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | refused [1] |
| first-0_open-2 | OPENED (wrong): opened sectors 3000 to 4499 [2] | OPENED (wrong): opened sectors 3000 to 4499 [2] | OPENED (wrong): opened sectors 3000 to 4499 [2] | refused [1] |
| last-100_open-99 | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | refused [1] |
| first-gt-last_open-5 | OPENED (wrong): opened sectors 0 to -401 [2] | refused [1] | refused [1] | refused [1] |

### open-sectors, target tag

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| neg-first-sector | OPENED (wrong): opened a bad sector range, -10 to 2999 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| neg-last-sector | OPENED (wrong): opened a bad sector range, 0 to -1 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| neg-both-sectors | OPENED (wrong): opened a bad sector range, -20 to -11 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| last-before-first | OPENED (wrong): opened a bad sector range, 2000 to 999 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| first-equals-last | reads (1 sector) [0] | reads (1 sector) [0] | reads (1 sector) [0] | reads (1 sector) [0] |

### listing, target tag

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3 | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4 | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| tracks-5-7 | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| tracks-1-3_data-3 | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4_data-2 | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | PASS [0] | PASS [0] |
| first-sentinel | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| last-sentinel | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| both-sentinel | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| first-0 | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | PASS [0] |
| last-100 | PASS [0] | PASS [0] | FAIL: 3 unexpected [1] | PASS [0] |
| first-gt-last | PASS [0] | PASS [0] | PASS [0] | PASS [0] |

### listing-real-metadata, target tag

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3_varlen | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4_varlen | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | FAIL: 1 unexpected [1] | FAIL: 1 unexpected [1] |
| tracks-5-7_varlen | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] |
| tracks-1-3_data-3_varlen | PASS [0] | PASS [0] | PASS [0] | PASS [0] |

### open, target ubuntu

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3_open-1 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-1-3_open-3 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-1-3_open-0 | OPENED (wrong): opened sectors -402 to -402 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-4 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-99 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_open-257 | OPENED (wrong): opened sectors 0 to 1499 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_data-3_open-3 | OPENED (wrong): opened sectors 3000 to 4499 [2] | refused [1] | refused [1] | refused [1] |
| tracks-1-3_data-3_open-2 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-4 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-2 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-2-4_open-5 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-5-7_open-5 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-5-7_open-7 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-5-7_open-4 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-5-7_open-8 | OPENED (wrong): opened sectors 4500 to -401 [2] | refused [1] | refused [1] | refused [1] |
| tracks-97-99_open-99 | reads [0] | reads [0] | reads [0] | reads [0] |
| tracks-2-4_data-2_open-2 | OPENED (wrong): opened sectors 0 to 1499 [2] | refused [1] | refused [1] | refused [1] |

### open-invalid-disc, target ubuntu

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| first-sentinel_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| last-sentinel_open-1 | OPENED (wrong): opened sectors -401 to 1499 [2] | refused [1] | refused [1] | refused [1] |
| both-sentinel_open-1 | OPENED (wrong): opened sectors -401 to -401 [2] | refused [1] | refused [1] | refused [1] |
| first-0_open-1 | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | refused [1] |
| first-0_open-2 | OPENED (wrong): opened sectors 3000 to 4499 [2] | OPENED (wrong): opened sectors 3000 to 4499 [2] | OPENED (wrong): opened sectors 3000 to 4499 [2] | refused [1] |
| last-100_open-99 | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | OPENED (wrong): opened sectors 1500 to 2999 [2] | refused [1] |
| first-gt-last_open-5 | OPENED (wrong): opened sectors 0 to -401 [2] | refused [1] | refused [1] | refused [1] |

### open-sectors, target ubuntu

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| neg-first-sector | OPENED (wrong): opened a bad sector range, -10 to 2999 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| neg-last-sector | OPENED (wrong): opened a bad sector range, 0 to -1 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| neg-both-sectors | OPENED (wrong): opened a bad sector range, -20 to -11 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| last-before-first | OPENED (wrong): opened a bad sector range, 2000 to 999 [2] | refused (FAILED) [1] | refused (FAILED) [1] | refused (FAILED) [1] |
| first-equals-last | reads (1 sector) [0] | reads (1 sector) [0] | reads (1 sector) [0] | reads (1 sector) [0] |

### listing, target ubuntu

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3 | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4 | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| tracks-5-7 | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| tracks-1-3_data-3 | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4_data-2 | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | PASS [0] | PASS [0] |
| first-sentinel | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| last-sentinel | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | PASS [0] | PASS [0] |
| both-sentinel | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| first-0 | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | FAIL: 2 unexpected [1] | PASS [0] |
| last-100 | PASS [0] | PASS [0] | FAIL: 3 unexpected [1] | PASS [0] |
| first-gt-last | PASS [0] | PASS [0] | PASS [0] | PASS [0] |

### listing-real-metadata, target ubuntu

| case | master (base) | posted patch | 11-27 revision | new revision |
|---|---|---|---|---|
| tracks-1-3_varlen | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
| tracks-2-4_varlen | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | FAIL: 1 unexpected [1] | FAIL: 1 unexpected [1] |
| tracks-5-7_varlen | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] | FAIL: 3 unexpected [1] |
| tracks-1-3_data-3_varlen | PASS [0] | PASS [0] | PASS [0] | PASS [0] |
