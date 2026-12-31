# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "livn",
#   "zarr>=3",
# ]
# ///
import tempfile
import uuid
from pathlib import Path

from livn.data.rsf import load, preparations, store
from livn.env import Env
from livn.policy import BiphasicPulsePolicy
from livn.system import Monolayer

# Two cultures out of a lab plan: when a step starts, in the plan's own time unit,
# what it does, in which incubator and to which culture
PLAN = [
    (0, "replace-cells", "n1", "cn4"),
    (18, "stimulate", "s2", "cs4"),
    (26, "stimulate", "n3", "cn4"),
    (32, "stimulate", "s3", "cs4"),
    (46, "stimulate", "s4", "cs4"),
    (51, "replace-cells", "s4", "cs4"),
    (59, "stimulate", "s4", "cs4"),
    (67, "replace-cells", "n3", "cn4"),
    (84, "stimulate", "n4", "cn4"),
]
ELECTRODE = 0
DURATION = 100.0  # ms simulated per stimulation

out = Path(tempfile.mkdtemp(prefix="lab-plan-"))
cultures = {}  # name -> its network and preparation
recordings = []


def new_cells(name, seed):
    env = Env(Monolayer(total_cells=200, seed=seed), seed=seed).init()
    env = env.apply_model_defaults().record_spikes().record_membrane_current()
    cultures[name] = env, {"id": uuid.uuid4().hex, "label": name}


for step, (start, action, incubator, name) in enumerate(PLAN):
    if action == "replace-cells" or name not in cultures:
        new_cells(name, seed=step)
    if action != "stimulate":
        continue

    env, prep = cultures[name]
    pulses = BiphasicPulsePolicy(
        n_channels=env.io.num_channels,
        channels=[ELECTRODE],
        amplitude_uA=50.0,
        pulse_times=[10.0, 60.0],
    )
    run = env.run(DURATION, stimulus=pulses)
    print(f"{start:>3}  {name} in {incubator}: {len(run.spike_times)} spikes")

    path = out / f"{start:03d}-{name}"
    labels = {"planned_start": start, "incubator": incubator}
    program = {"policy": pulses, "labels": labels}
    store(run, path, env, prep=prep, programs=[program])
    recordings.append(load(path).recording)

print(f"\nThe sessions are in {out}. The same cells were stimulated at")
for sessions in preparations(recordings).values():
    starts = [recording.labels(0)["planned_start"] for recording in sessions]
    print(f"  {sessions[0].prep['label']}: {', '.join(map(str, starts))}")
