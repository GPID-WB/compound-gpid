# Training offers

What is the average effect of a training offer on monthly earnings in the
population represented by the survey weights?

Each row of the made-up survey in `data/survey.csv` identifies one adult by
`id`. Half of each group (`stratum`) received an offer at random (`offer`
equals 1 for an offer and 0 otherwise). The outcome is next month's
`earnings` in currency units. Each adult represents `weight` adults.

Run `python pipeline.py` to write the estimation log and the study report.
