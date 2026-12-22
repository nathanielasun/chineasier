# `06.11a` The service

1. **its first line lists its scorers and versions**: started as `python -m speech DIR`,
   the service writes as its first line of standard output one JSON object with `ready`
   true, `scorers` a list in which each entry has a text `name` and a `version` that
   reads as a scorer's version, and `memory_mb` a number. Each scorer in the service's
   table `SCORERS` is listed there with its version. Nothing stands before that line,
   and nothing but messages stands on standard output: what it logs, and what an
   operation prints, with `print` or by writing to descriptor 1, is on standard error.
   What was written there just before the process died, by an abort, a kill or an exit,
   is there too. Started with standard error closed, the service writes its first line
   and its answers all the same, and nothing else on standard output.
   Started with no `DIR`, or with more than
   one, it writes no line to standard output and ends with status 2.
   - test
2. **With the network off, and the project's environment made beforehand, the default command starts the service**:
   `uv run --no-sync --offline --project SPEECH python -u -m speech DIR`, run from a folder
   that is not the project's and with an environment in which no network can be reached,
   writes the first line and answers a `ping`.
   - test
3. **With its input closed it is gone within `shutdown_ms`**: started directly and started
   by the default command, the service has ended, with status 0, within `shutdown_ms` of
   its input closing. With its input held open and the process that started it killed, it
   has ended within `shutdown_ms` of that.
   - test
4. **what it holds in memory, which is under `service_mem_max`**: `ping` is answered with
   the request's `id`, `ok` true and `memory_mb`, a number above 0, under
   `service_mem_max` and in keeping with what the system reports the process to hold.
   Several requests on several lines are answered in their order, each with its own `id`,
   also where the input is closed straight after them. An answer may carry `ms`, a number
   that is not negative, besides the fields named here. An operation the service does not have, a line that is no request,
   and an operation that raises are each answered with `ok` false and `error`, and a
   `ping` sent after each is still answered. With nobody reading standard error, an
   operation that raises is still answered so, one that prints is still answered with
   `ok` true, the `ping` after either is answered, and the service ends with status 0.
   - test
