# External scheduler

The daily run is started by an AWS EventBridge rule, not by a cron in the workflow.
GitHub started scheduled runs 4 to 20 hours late (October to December 2026), so
`daily-build.yml` has no `schedule:` trigger; the rule calls GitHub's
`workflow_dispatch` API at 11:00 UTC every day with `scheduled: true`.

## Current state

| What | Where |
|---|---|
| Rule `nfn-daily-build`, cron `0 11 * * ? *` | Andrew's AWS account, EventBridge, event bus `default` |
| API destination `github-nfn-daily-build-dispatch` | same account |
| Connection `github-nfn-openspec` (holds the token) | same account |
| Token `nfn-eventbridge-daily-trigger` | Kyle's GitHub account; fine-grained, Actions read and write on `nfn-openspec` only; **no expiration** (created 2026-12-16) |

If the daily run stops appearing: check the rule's **Monitoring** tab for failed
invocations, then check that the token still exists on Kyle's side. Without a run no
`pipeline-failure` issue opens, so the CloudWatch alarm in step 5 is the only warning.
A manual run (`gh workflow run daily-build.yml`) covers a missed day.

To rotate the token: Kyle creates a new one as described under "Token", Andrew checks
it with the `curl` call, then edits the connection and pastes `Bearer <new token>`.
Nothing else changes.

The rest of this page is the original setup, kept for rebuilding it. Two parts: a
GitHub token (Kyle), then EventBridge (Andrew), in that order.

## Token (Kyle)

The repository is under Kyle's personal account, and a fine-grained token can only
reach repositories its creator owns, so Kyle has to create it.

1. GitHub -> profile picture -> **Settings** -> **Developer settings** ->
   **Personal access tokens** -> **Fine-grained tokens** -> **Generate new token**.
2. **Token name:** `nfn-eventbridge-daily-trigger`
3. **Description:** `Lets AWS EventBridge start the daily-build workflow. Used nowhere else.`
4. **Resource owner:** `KyleWeiland`
5. **Expiration:** "No expiration" (what the current token uses), or a date if you
   would rather renew it. Tell Andrew the date you chose.
6. **Repository access:** **Only select repositories** -> `nfn-openspec`
7. **Permissions** -> **Repository permissions** -> **Actions: Read and write**.
   ("Metadata: Read-only" is added automatically.) Nothing else, and no account
   permissions.
8. **Generate token**, and copy the value (`github_pat_...`). It is shown once.
9. Send it to Andrew through something that is not chat history or email in the
   clear: a password manager share or a one-time secret link.

What the token can do: start, cancel and re-run workflows in `nfn-openspec`, and read
their logs. It cannot read or push code, change settings, or touch any other
repository. Revoke it at any time from the same page; the only effect is that the
daily run stops being triggered.

## Check the token (Andrew)

Before putting it into AWS, with the token in the environment variable `GH_PAT`:

```bash
curl -sS -o /dev/null -w "%{http_code}\n" -X POST \
  -H "Authorization: Bearer $GH_PAT" \
  -H "Accept: application/vnd.github+json" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  https://api.github.com/repos/KyleWeiland/nfn-openspec/actions/workflows/daily-build.yml/dispatches \
  -d '{"ref":"main"}'
```

`204` means it worked and a run has started (a normal manual run; let it finish or
cancel it). `401` is a bad token, `403`/`404` is a token without access to the
repository or without the Actions permission.

## EventBridge (Andrew)

Region: any; use the one the old NFN rules were in. Console names below are as of
late 2026 and may have moved slightly.

### 1. Connection

EventBridge -> **Integration** -> **API destinations** -> **Connections** tab ->
**Create connection**.

| Field | Value |
|---|---|
| Connection name | `github-nfn-openspec` |
| Destination type | Other |
| Authorization type | **API key** |
| API key name | `Authorization` |
| Value | `Bearer github_pat_...` (the word `Bearer`, a space, then the token) |

EventBridge keeps the value in Secrets Manager itself. To rotate the token later, edit
this connection and paste the new value; nothing else changes.

### 2. API destination

Same page -> **API destinations** tab -> **Create API destination**.

| Field | Value |
|---|---|
| Name | `github-nfn-daily-build-dispatch` |
| API destination endpoint | `https://api.github.com/repos/KyleWeiland/nfn-openspec/actions/workflows/daily-build.yml/dispatches` |
| HTTP method | `POST` |
| Invocation rate limit per second | `1` |
| Connection | Use an existing connection -> `github-nfn-openspec` |

### 3. Rule

EventBridge -> **Buses** -> **Rules** -> event bus `default` -> **Create rule**.

| Field | Value |
|---|---|
| Name | `nfn-daily-build` |
| Rule type | **Schedule** (if the console offers EventBridge Scheduler instead, choose "Continue to create rule"; Scheduler cannot call an API destination directly) |
| Schedule pattern | Cron expression `0 11 * * ? *` (11:00 UTC daily; rule crons are always UTC) |
| Target type | **EventBridge API destination** |
| API destination | Use an existing one -> `github-nfn-daily-build-dispatch` |
| Header parameters | `Accept` = `application/vnd.github+json` and `X-GitHub-Api-Version` = `2022-11-28` |
| Execution role | Create a new role for this specific resource |
| Additional settings -> Configure target input | **Constant (JSON text)**: `{"ref":"main","inputs":{"scheduled":"true"}}` |
| Retry policy -> Maximum age of event | `1` hour |
| Retry policy -> Retry attempts | `3` |

The `scheduled` input exists only after the workflow change is merged; GitHub rejects
an input the workflow does not declare (HTTP 422). Before the merge, the body
`{"ref":"main"}` works and produces an ordinary manual run.

The short retry window matters: the default retries for 24 hours, and a call that
succeeds late would start a second run on top of the next day's.

### 4. First run

There is no "run now" for a scheduled rule. Either wait for 11:00 UTC, or set the cron
to a few minutes ahead (for 14:35 UTC: `35 14 * * ? *`), watch the Actions tab for a
run with the `workflow_dispatch` event, then set it back to `0 11 * * ? *`.

Check two things on that first call: the run appears, and the rule's **Monitoring** tab
shows 1 invocation and 0 failed. GitHub requires a `User-Agent` header and EventBridge
sends its own; if the call fails with 403 and a message about user agents, add a
`User-Agent` = `nfn-eventbridge` header parameter to the rule target.

### 5. Know when it stops working

Without a run there is no `pipeline-failure` issue, so a dead token is silent.

- CloudWatch -> **Alarms** -> **Create alarm** -> metric **Events > By Rule Name >
  `nfn-daily-build` > FailedInvocations**, statistic Sum, period 1 day, threshold
  `>= 1`, treat missing data as good, notify an SNS topic with your email.
- If the token has an expiry date, put it in a calendar a week ahead and record it
  under "Current state" above. The current token does not expire.
