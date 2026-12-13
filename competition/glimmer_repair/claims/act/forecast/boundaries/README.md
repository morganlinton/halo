# When a passing example hides a Python version change

A wrapper must match a requested CPython version. Both routes pass an ordinary example. A second input separates them. Reversing the target, the installed route and the option order tests whether always editing or choosing the first option could work. Half of the installations already match.

We kept these tasks out of training and model selection. They measure fixture solvability only. The scripted teacher sees recorded behavior for the target, selects a distinguishing input and checks the remaining inputs. Tickets ask for a reference check. We have no model score for consulting documentation.

Linkup searched Python documentation, changelogs and CPython discussions. Four examples that shaped probes were [Unicode indentation](https://github.com/python/cpython/issues/131791), [one observation for quantiles](https://github.com/python/cpython/issues/110150), [a single leading slash on Windows](https://github.com/python/cpython/issues/125283) and [unequal iterables with strict map](https://github.com/python/cpython/issues/119793). The catalog ranks reading leads by search position and term occurrence. A link can discuss another release. The installed runtimes determine the labels. Type, value and exception class name matter, including renames. A difference between adjacent pins does not date the first affected release.

## Offline replay

From the entry checkout use Python 3.12. The overlap check needs Git history including 7229a27f. It screens wording against historical requests. Related variants within this suite belong together.

```sh
m=competition.glimmer_repair.claims.act.forecast.boundaries
python -m "$m.catalog"
python -m "$m.archive"
python -m "$m.overlap"
```

To repeat the native measurements, set P39 through P314 to executable paths for CPython 3.9.25, 3.10.22, 3.11.17, 3.12.15, 3.13.17 and 3.14.10 in that order. The original host was macOS arm64. Each interpreter runs the local probes twice with different hash seeds. Downloaded text never executes.

```sh
out=$(mktemp -d)
python -m "$m.catalog" --out "$out" --interpreters "$P39" "$P310" "$P311" "$P312" "$P313" "$P314"
cmp "$out/tickets.json" competition/glimmer_repair/claims/act/forecast/boundaries/tickets.json
```

## Optional paid source refresh

Only the refresh needs a Linkup account. Keep CACHE and the owner-readable credential file KEY_FILE outside the checkout. The following reconstructs the query batches. Live rankings, retries and costs can change. The frozen archive keeps queries, URLs and page hashes. It excludes page bodies. Run the offline commands for the submitted snapshot.

```sh
python -m "$m.queries" "$out/observations" > "$out/edges"
python -m "$m.queries" "$out/observations" --audit > "$out/versions"
python -m "$m.queries" "$out/observations" --compatibility > "$out/issues"
python -m "$m.mine" "$CACHE" "$KEY_FILE" --stop 1098
python -m "$m.mine" "$CACHE" "$KEY_FILE" --queries "$out/edges" --stop 1035
python -m "$m.mine" "$CACHE" "$KEY_FILE" --queries "$out/versions" --stop 128
python -m "$m.mine" "$CACHE" "$KEY_FILE" --queries "$out/issues" --stop 36 --fetch 3800
python -m "$m.catalog" --out "$out" --cache "$CACHE"
python -m "$m.archive" --out "$out" --cache "$CACHE"
```
