# CycleLedger

Measure machine cycle duration, variability and time over target from interleaved event logs.

[Cyberstorm007](https://github.com/Cyberstorm007) · [MIT](LICENSE) · [Tests](https://github.com/Cyberstorm007/cycleledger/actions/workflows/tests.yml)

## Run the example

Use Python 3.11 or newer. No external packages, accounts or network connections are needed after download.

```sh
git clone https://github.com/Cyberstorm007/cycleledger.git
cd cycleledger
python3 cycleledger.py example.csv --target 30
python3 -m unittest -v
```

Compare the output with [report.json](report.json).

## Interpretation

The sample contains two completed cycles on A lasting 20 and 40 seconds. At a 30-second target, A has a median of 30 seconds and 10 excess seconds. B has a completed cycle exactly at target and an unfinished one.

Supply a UTF-8 CSV with machine,time,event headers. Use ISO timestamps with offsets. Each machine must alternate start and finish in chronological order. A new start can coincide with a previous finish. Zero-length cycles and orphan finishes are errors. One unfinished cycle per machine is flagged and excluded from statistics.

P95 uses the nearest-rank method. Excess sums only positive differences above target. A small sample can make P95 equal the maximum. Idle gaps between cycles do not contribute to duration. Memory usage scales with completed cycles. Invalid inputs return status 2.

## Contributions

Open an issue with a minimal synthetic input, command and expected result. For code changes, add a regression test and run the example and test suite above. Preserve existing author credits.


## Different machines, different targets

Run `python3 cycleledger.py example.csv --target 30 --targets '{"A":45,"B":20}'`. A has no late completions and B exceeds its target by 10 seconds. Unspecified machines use the default target. Unknown machine names raise an error to catch mistakes.
