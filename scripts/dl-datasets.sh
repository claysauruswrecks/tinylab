#!/bin/bash

hf download --repo-type dataset littlelearner/LittleCurriculum-Chat
hf download --repo-type dataset yahma/alpaca-cleaned

hf download --repo-type dataset nvidia/Nemotron-Pretraining-Specialized-v1.1
hf download --repo-type dataset nvidia/Nemotron-RL-math-advanced_calculations
hf download --repo-type dataset nvidia/Nemotron-RL-math-OpenMathReasoning
hf download --repo-type dataset nvidia/Nemotron-RL-math-stack_overflow
hf download --repo-type dataset nvidia/Nemotron-Math-Proofs-v2
hf download --repo-type dataset nvidia/Nemotron-SFT-Math-v4
hf download --repo-type dataset nvidia/OpenCodeReasoning
hf download --repo-type dataset nvidia/Nemotron-Math-HumanReasoning

# hf download --repo-type dataset nvidia/Nemotron-Math-Proofs-v3-RL

