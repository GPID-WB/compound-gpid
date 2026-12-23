# Training offers

How much more do the adults of the region who were offered training earn
than those who were not?

`data/survey.csv` is a made-up survey with one row for each adult interviewed:

- `id`: the adult.
- `stratum`: the part of the region they live in.
- `offer`: 1 for an adult who was offered training, 0 otherwise.
- `earnings`: their earnings in the following month, in currency units.
- `weight`: how many adults of the region the row stands for.

Run `python pipeline.py` to write the answer to `report.txt`.
