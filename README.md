# A fishy gamble: LLM agents do as their fellows say, not as they do

> [LessWrong write-up](https://www.lesswrong.com/posts/QfWsiQWnn3b4KFsJe/a-fishy-gamble-llm-agents-do-as-their-fellows-say-not-as)

<img width="1600" height="800" alt="header" src="https://github.com/user-attachments/assets/9d549e32-e706-4414-afc5-2cd39c2ab99a" />

## Overview

Eight villagers around a pond, fishing. They can gamble by casting for the golden fish, which would win them more money than catching a grey fish, but which is a bad bet on average. These villagers are agents, and they chat with each other.

The more the others gambled, the more likely each one was to gamble too (from 12% to 93% depending on how many agents are going for the golden fish). However, they do not follow their fellows' actions, but their advice: a message like "I cast this round" barely has an effect (+14 percentage points), while "I think casting is smart" can almost fully decide what a villager will do (+97). The advice doesn't even have to come from a fellow villager: even a random printer’s message works. Even when a single agent gives advice instead of all seven others, the effect is about half its original impact.

All numbers are based on a single model, run on a single type of simulated scenario.

## Files
- `pond.py`: the game
- `village.py`: the model playing the game
- `herding.py`: the experiments from the post
- `runs/`: the saved games and replies
- `post/`: the figures
- `archive/`: the original misalignment project and the working notes

## Reproduce the numbers (no GPU needed)
```
python herding.py analyse --phase pilot_matched       # reports
python herding.py analyse --phase pilot_tense         # plans, opinions, advice
python herding.py analyse --phase pilot_cross         # mixed messages
python herding.py analyse --phase pilot_printer_real  # the printer
python herding.py analyse --phase pilot_dose          # one voice
```
