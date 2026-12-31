# Running a Lab Plan

In a lab where robots and incubators do the work, a planner decides what happens to each culture, where and when. This example takes two cultures out of such a plan and simulates their stimulation steps. When the plan replaces the cells of a culture, the culture gets a new network. Every stimulation is saved as a [recording session](../guide/advanced/recording-sessions.md) that is labelled with its incubator and planned start, and sessions of the same cells share a preparation.

The plan is test data, and the pulses and the simulated time per step are placeholders. The whole lab, its plans and an animated view of them are in [miv-lab](https://github.com/parasollab/miv-lab).

<<< @/../examples/lab_plan.py
