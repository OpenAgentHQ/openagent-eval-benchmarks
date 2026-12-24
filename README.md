# OpenAgent Eval community benchmarks

Aggregate-only results that [OpenAgent Eval](https://github.com/OpenAgentHQ/openagent-eval) users choose to share, so you can see how your scores compare with other runs on similar tasks.

Each entry is a small summary of one evaluation run: mean scores, the number of evaluated items and a few coarse settings. No prompts, answers, documents or per-item results are ever part of an entry. The current distributions are in [SUMMARY.md](SUMMARY.md).

The design is [RFC 0001](https://github.com/OpenAgentHQ/openagent-eval/blob/main/docs/rfcs/0001-opt-in-community-benchmarks.md), with the decisions recorded in [openagent-eval#438](https://github.com/OpenAgentHQ/openagent-eval/issues/438).

## Submit an entry

Submissions are opt-in, one run at a time. OpenAgent Eval never sends anything on its own.

1. Preview what would be shared. This works offline:

   ```bash
   oaeval benchmark preview latest --task general_qa
   ```

2. Submit it:

   ```bash
   oaeval benchmark submit latest --task general_qa
   ```

   The command shows the payload and asks you to confirm, then opens a pre-filled issue in this repository in your browser. The payload is part of the form's address, so GitHub receives it as soon as the form loads. It becomes public only when you select **Submit new issue**.

   Submit the full report that `oaeval run` saved, by its ID or `latest`. A JSON export made with `--output json` keeps only a few example results, so it is rejected.

A check runs on every submission and labels it `valid` or `needs-fix`. A maintainer then reviews it and adds `accepted`, which publishes it to `entries/v1/` and updates `SUMMARY.md`.

Please submit the payload exactly as the command produced it. Edited entries that add fields or change the format are rejected.

## What an entry contains

Schema version 1, defined in [schema/v1.json](schema/v1.json). Every field is listed; anything else is rejected.

| Field | Contents |
|-------|----------|
| `schema_version` | `1` |
| `openagent_eval_version` | The OpenAgent Eval version that produced the run |
| `task` | One of `general_qa`, `customer_support`, `technical_docs`, `code`, `legal`, `medical`, `finance`, `education`, `ecommerce`, `other` |
| `pipeline` | `rag` or `agent` |
| `sample_count` | Successful evaluations in the run, at least 10 |
| `metrics` | Mean scores of built-in quality metrics over the items that didn't fail, from 0 to 1, rounded to 2 decimal places. Each metric was scored on at least 10 such items |
| `config.retriever` | A built-in retriever name, or `other` |
| `config.top_k` | Retrieval depth bucket: `1-3`, `4-5`, `6-10`, `11-20` or `21+` (an unset `k` counts as the default of 5), or `null` |

Example:

```json
{
  "config": {
    "retriever": "chroma",
    "top_k": "4-5"
  },
  "metrics": {
    "context_precision": 0.62,
    "faithfulness": 0.81
  },
  "openagent_eval_version": "0.4.11",
  "pipeline": "rag",
  "sample_count": 12,
  "schema_version": 1,
  "task": "general_qa"
}
```

## Reading the results

[SUMMARY.md](SUMMARY.md) shows the 25th percentile, median and 75th percentile of each metric per task, pipeline and OpenAgent Eval release. A metric appears in a table only once 3 or more entries report it, so no single submission is shown on its own.

These are descriptive distributions, not a leaderboard. Runs use different datasets, models and settings, so a higher median does not mean one setup is better than another.

- **Direction:** higher is better, except for `hallucination`, where 0 is the best score.
- **Releases:** entries are grouped by release, such as 1.0 or 1.1, because a new release can score the same answers differently. For example, 1.1 changed `answer_relevancy`, `safety` and `hallucination`.
- **Scoring method:** some metrics, such as `faithfulness` and `hallucination`, use a language model when it is installed and simpler word matching when it isn't. Entries don't record which one was used, so scores for the same metric may not be directly comparable.

## Privacy

- Entries are public.
- GitHub receives the payload when your browser loads the form, before you file anything.
- Because you file the issue from your own GitHub account, your GitHub username is public on it.
- GitHub sees network details such as your IP address when you file an issue. This project runs no server of its own and keeps no request logs; GitHub's own logging and retention apply.
- Aggregate scores are not a guarantee of anonymity, especially for a small or unusual dataset.

## Removal

Entries stay published until someone asks for them to be removed. To remove one, open a [removal request](../../issues/new?template=removal-request.yml). You don't need to give a reason. See [MODERATION.md](MODERATION.md) for what happens next. Once public data has been copied or cached elsewhere, complete removal may not be possible.

## Maintainers

Operated and moderated by the OpenAgentHQ maintainer, @himanshu231204.

## License

MIT, see [LICENSE](LICENSE).
