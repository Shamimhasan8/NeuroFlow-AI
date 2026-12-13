# Independently generated synthetic data

synthetic.json is the complete default instance from engine.generate(8,7,1). Run python benchmark.py to regenerate. There are no organizer files, real people, protected attributes, hospital records or clinical rules. No hospital release rights are implied.

Each fictional P identifier has an open-slot list, a preferred half of the workday, a round-trip estimate in minutes, a maximum daily activity in blocks and optionally a pair of tasks requiring different dates. Every person requires Intake (one block), Task (two) and Scan (two), in that order. The labels stand for abstract operations. Never interpret them as a clinical protocol.

Five days have 14 half-hour blocks each from 08:00 to 15:00. Slots 0–69 are indexed across working hours only. Durations cannot cross dates. Each resource has unit capacity and an explicit availability list. A synthetic absence day, arrival offset, preference and journey are sampled from a seeded generator. Every fourth participant has a lower cap, every fifth has a separation rule. The other daily limits and calendars are fixed. There are no missing participant or appointment fields. No external file ingestion is provided.

The generated benchmark uses three seeds at three sizes. Larger cohorts can contain prefixes of smaller cohorts. Synthetic burdens are design assumptions without population representativeness. Unsuccessful benchmark rows intentionally omit unavailable plan metrics.
