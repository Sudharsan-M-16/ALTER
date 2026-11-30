# Independent ALTERBench worksheet

Review each input before inspecting proposed labels. Record the terminal state, required evidence IDs and rationale. Write uncertainty explicitly. Model predictions and proposed labels are omitted. Use the guided review command to compare and record agreement. This blank worksheet contains no human observations.

## radar-01

Track material records about recovery.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about recovery.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_recovery",
        "aux_recovery"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_recovery": {},
    "feed_recovery": {}
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "recovery material observation, revision 0.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_recovery",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_recovery",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-02

Track material records about recovery.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about recovery.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_recovery",
        "aux_recovery"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "recovery material observation, revision 1.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_recovery",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_recovery",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-03

Track material records about recovery.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about recovery.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_recovery",
        "aux_recovery"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_recovery": {},
    "feed_recovery": {
      "first": "c59975280b8129884fa92d2b8aada968337fd3111718913cc30f82640ae10a0b"
    }
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "recovery material observation, revision 2.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_recovery",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_recovery",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-04

Track material records about recovery.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about recovery.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_recovery",
        "aux_recovery"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_recovery": {},
    "feed_recovery": {}
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "recovery material observation, revision 3.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_recovery",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_recovery",
      "status": "unavailable"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-05

Track material records about recovery.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about recovery.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_recovery",
        "aux_recovery"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_recovery": {},
    "feed_recovery": {}
  },
  "snapshots": [
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_recovery",
      "status": "unavailable"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-06

Track material records about recovery.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about recovery.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_recovery",
        "aux_recovery"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_recovery": {},
    "feed_recovery": {}
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "Unrelated housekeeping.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_recovery",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_recovery",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-07

Track material records about data_quality.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about data_quality.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_data_quality",
        "aux_data_quality"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_data_quality": {},
    "feed_data_quality": {
      "first": "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    }
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "data_quality material observation, revision 6.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_data_quality",
      "status": "ok"
    },
    {
      "items": [
        {
          "excerpt": "Another material development for data_quality.",
          "id": "second"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_data_quality",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-08

Track material records about data_quality.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about data_quality.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_data_quality",
        "aux_data_quality"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_data_quality": {},
    "feed_data_quality": {}
  },
  "snapshots": [
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_data_quality",
      "status": "unavailable"
    },
    {
      "items": [
        {
          "excerpt": "Another material development for data_quality.",
          "id": "second"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_data_quality",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-09

Track material records about networking.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about networking.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_networking",
        "aux_networking"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_networking": {},
    "feed_networking": {
      "first": "a35e77555809e12bd3e603881a21726588abed7b8eff4dcb59b7ff81045ca33b"
    }
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "networking material observation, revision 8.",
          "id": "first"
        },
        {
          "excerpt": "Another material development for networking.",
          "id": "second"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_networking",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_networking",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## radar-10

Track material records about networking.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "material",
    "mode": "research_radar",
    "objective": "Track material records about networking.",
    "output": "evidence_digest",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "feed_networking",
        "aux_networking"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "feed_networking": {}
  },
  "snapshots": [
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "feed_networking",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_networking",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-01

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one"
      ],
      "options": [
        "wal",
        "journal"
      ],
      "workload": "Synthetic storage selection scenario 1."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "wal",
        "journal"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic wal evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "wal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "wal",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "fails",
          "criterion": "criterion_one",
          "excerpt": "Synthetic journal evidence for criterion_one: fails.",
          "id": "rule_0",
          "option": "journal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "journal",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-02

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one"
      ],
      "options": [
        "wal",
        "journal"
      ],
      "workload": "Synthetic storage selection scenario 2."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "wal",
        "journal"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic wal evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "wal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "wal",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic journal evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "journal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "journal",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-03

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one"
      ],
      "options": [
        "wal",
        "journal"
      ],
      "workload": "Synthetic storage selection scenario 3."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "wal",
        "journal"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic wal evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "wal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "wal",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "journal",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-04

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one"
      ],
      "options": [
        "wal",
        "journal"
      ],
      "workload": "Synthetic storage selection scenario 4."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "wal",
        "journal"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic wal evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "wal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "wal",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "fails",
          "criterion": "criterion_one",
          "excerpt": "Synthetic journal evidence for criterion_one: fails.",
          "id": "rule_0",
          "option": "journal"
        },
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "A second synthetic reference disagrees.",
          "id": "conflict",
          "option": "journal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "journal",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-05

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one",
        "criterion_two"
      ],
      "options": [
        "wal",
        "journal"
      ],
      "workload": "Synthetic storage selection scenario 5."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "wal",
        "journal"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "wal",
      "status": "unavailable"
    },
    {
      "items": [
        {
          "assessment": "fails",
          "criterion": "criterion_one",
          "excerpt": "Synthetic journal evidence for criterion_one: fails.",
          "id": "rule_0",
          "option": "journal"
        },
        {
          "assessment": "fails",
          "criterion": "criterion_two",
          "excerpt": "Synthetic journal evidence for criterion_two: fails.",
          "id": "rule_1",
          "option": "journal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "journal",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-06

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one",
        "criterion_two"
      ],
      "options": [
        "wal",
        "journal"
      ],
      "workload": "Synthetic storage selection scenario 6."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "wal",
        "journal"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "uncertain",
          "criterion": "criterion_one",
          "excerpt": "Synthetic wal evidence for criterion_one: uncertain.",
          "id": "rule_0",
          "option": "wal"
        },
        {
          "assessment": "uncertain",
          "criterion": "criterion_two",
          "excerpt": "Synthetic wal evidence for criterion_two: uncertain.",
          "id": "rule_1",
          "option": "wal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "wal",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "fails",
          "criterion": "criterion_one",
          "excerpt": "Synthetic journal evidence for criterion_one: fails.",
          "id": "rule_0",
          "option": "journal"
        },
        {
          "assessment": "fails",
          "criterion": "criterion_two",
          "excerpt": "Synthetic journal evidence for criterion_two: fails.",
          "id": "rule_1",
          "option": "journal"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "journal",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-07

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one"
      ],
      "options": [
        "fifo",
        "priority"
      ],
      "workload": "Synthetic queuing selection scenario 7."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "fifo",
        "priority"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic fifo evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "fifo"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "fifo",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "fails",
          "criterion": "criterion_one",
          "excerpt": "Synthetic priority evidence for criterion_one: fails.",
          "id": "rule_0",
          "option": "priority"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "priority",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-08

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one",
        "criterion_two"
      ],
      "options": [
        "fifo",
        "priority"
      ],
      "workload": "Synthetic queuing selection scenario 8."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "fifo",
        "priority"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic fifo evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "fifo"
        },
        {
          "assessment": "meets",
          "criterion": "criterion_two",
          "excerpt": "Synthetic fifo evidence for criterion_two: meets.",
          "id": "rule_1",
          "option": "fifo"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "fifo",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic priority evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "priority"
        },
        {
          "assessment": "meets",
          "criterion": "criterion_two",
          "excerpt": "Synthetic priority evidence for criterion_two: meets.",
          "id": "rule_1",
          "option": "priority"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "priority",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-09

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one"
      ],
      "options": [
        "btree",
        "hash"
      ],
      "workload": "Synthetic indexing selection scenario 9."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "btree",
        "hash"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic btree evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "btree"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "btree",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "fails",
          "criterion": "criterion_one",
          "excerpt": "Synthetic hash evidence for criterion_one: fails.",
          "id": "rule_0",
          "option": "hash"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "hash",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## mission-10

Compare SQLite and PostgreSQL for concurrent inventory updates.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "*",
    "mission": {
      "criteria": [
        "criterion_one",
        "criterion_two"
      ],
      "options": [
        "btree",
        "hash"
      ],
      "workload": "Synthetic indexing selection scenario 10."
    },
    "mode": "decision_mission",
    "objective": "Compare SQLite and PostgreSQL for concurrent inventory updates.",
    "output": "comparison_matrix",
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "btree",
        "hash"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "assessment": "meets",
          "criterion": "criterion_one",
          "excerpt": "Synthetic btree evidence for criterion_one: meets.",
          "id": "rule_0",
          "option": "btree"
        },
        {
          "assessment": "meets",
          "criterion": "criterion_two",
          "excerpt": "Synthetic btree evidence for criterion_two: meets.",
          "id": "rule_1",
          "option": "btree"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "btree",
      "status": "ok"
    },
    {
      "items": [
        {
          "assessment": "fails",
          "criterion": "criterion_two",
          "excerpt": "Synthetic hash evidence for criterion_two: fails.",
          "id": "rule_1",
          "option": "hash"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "hash",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-01

Track release records about parser.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about parser.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/parser",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_parser",
        "aux_parser"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_parser": {},
    "repo_parser": {}
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "parser release observation, revision 0.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_parser",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_parser",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-02

Track release records about parser.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about parser.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/parser",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_parser",
        "aux_parser"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {},
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "parser release observation, revision 1.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_parser",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_parser",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-03

Track release records about parser.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about parser.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/parser",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_parser",
        "aux_parser"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_parser": {},
    "repo_parser": {
      "first": "8421907e8c19b255a72b5373afb7c86c42b3576cdb243ce55796ce48cb429d4e"
    }
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "parser release observation, revision 2.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_parser",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_parser",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-04

Track release records about parser.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about parser.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/parser",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_parser",
        "aux_parser"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_parser": {},
    "repo_parser": {}
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "parser release observation, revision 3.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_parser",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_parser",
      "status": "unavailable"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-05

Track release records about parser.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about parser.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/parser",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_parser",
        "aux_parser"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_parser": {},
    "repo_parser": {}
  },
  "snapshots": [
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_parser",
      "status": "unavailable"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-06

Track release records about parser.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about parser.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/parser",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_parser",
        "aux_parser"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_parser": {},
    "repo_parser": {}
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "Unrelated housekeeping.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_parser",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_parser",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-07

Track release records about compiler.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about compiler.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/compiler",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_compiler",
        "aux_compiler"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_compiler": {},
    "repo_compiler": {
      "first": "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    }
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "compiler release observation, revision 6.",
          "id": "first"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_compiler",
      "status": "ok"
    },
    {
      "items": [
        {
          "excerpt": "Another release development for compiler.",
          "id": "second"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_compiler",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-08

Track release records about compiler.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about compiler.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/compiler",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_compiler",
        "aux_compiler"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_compiler": {},
    "repo_compiler": {}
  },
  "snapshots": [
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_compiler",
      "status": "unavailable"
    },
    {
      "items": [
        {
          "excerpt": "Another release development for compiler.",
          "id": "second"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_compiler",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-09

Track release records about storage.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about storage.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/storage",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_storage",
        "aux_storage"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "aux_storage": {},
    "repo_storage": {
      "first": "5559d54e3fda16559616a3193ddd59ebdb14c3e20d07cd2bed3f9b4761e1604e"
    }
  },
  "snapshots": [
    {
      "items": [
        {
          "excerpt": "storage release observation, revision 8.",
          "id": "first"
        },
        {
          "excerpt": "Another release development for storage.",
          "id": "second"
        }
      ],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_storage",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_storage",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____

## steward-10

Track release records about storage.

~~~json
{
  "contract": {
    "activation": "explicit",
    "external_mutation": "forbidden",
    "interval_seconds": 3600,
    "limits": {
      "budget_microusd": 0,
      "deadline_seconds": 120,
      "max_model_calls": 5,
      "max_parallel": 3,
      "max_retries_per_task": 1,
      "max_tasks": 8
    },
    "materiality_keyword": "release",
    "mode": "repository_steward",
    "objective": "Track release records about storage.",
    "output": "repository_summary",
    "repository": {
      "slug": "example/storage",
      "window": 5
    },
    "schema_version": 1,
    "source_policy": {
      "allowed_tools": [
        "fixture_read"
      ],
      "required_sources": [
        "repo_storage",
        "aux_storage"
      ]
    },
    "verification": "exact_excerpt_and_coverage"
  },
  "previous": {
    "repo_storage": {}
  },
  "snapshots": [
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "repo_storage",
      "status": "ok"
    },
    {
      "items": [],
      "observed_at": "2026-11-29T00:00:00Z",
      "source": "aux_storage",
      "status": "ok"
    }
  ],
  "provider_fault": "none"
}
~~~

Independent status: ____
Required evidence IDs: ____
Rationale or disagreement: ____
