# Last Light: Rooftop Relay - Q3 complete game

## Starting the game

Extract the submission ZIP and use PLAY_Q3_FINAL.bat in the main folder to open
the Windows build. This option does not require Python or Anaconda.

For the source version, use the activated lastlight environment with Python 3.11,
pygame 2.6.1, PyOpenGL 3.1.10 and numpy >=1.26,<3. Change to the folder containing
main.py and run:

```text
python main.py
```

In a fresh environment, install the packages with
`python -m pip install -r requirements.txt`. The PC needs an OpenGL compatibility
graphics driver. An internet connection is not needed to play.

## How to play

Restore the three rooftop relays by sending the amber beam through every cyan
mirror and into the green receiver. Keep the connection in place for 1.2 seconds
to complete the relay. Both sides of each mirror reflect the beam. Tall equipment
blocks it, but low solar panels and the player do not.

| Key | Action |
|---|---|
| WASD / arrow keys | Move |
| E | Turn the nearest mirror when close enough |
| Enter | Continue to the next rooftop after completing a relay |
| R | Restart the current relay, or the whole run after final victory |
| M | Mute or unmute the sound |
| + / - | Change the volume |
| H | Show or hide help; the victory screen stays visible |
| Escape | Close the game |

Click the window to give it keyboard focus. When the window loses focus, time
and charging pause. Restarting removes only the current relay's results, so
earlier completed relays still count. There is no persistent save file: closing
the game means starting a new run next time.

## The three levels

1. First Light uses two mirrors to introduce reflection and receiver charging.
2. Across the Block adds a third mirror and routes the beam around central equipment.
3. The Final Beacon uses four mirrors and a longer route with several turns.

Each rooftop has a different equipment layout. Completing a relay lights nearby
windows and plays a short melody. Enter works only after completion. Finishing
the third relay opens a victory panel showing total time and mirror rotations.
These totals include completed attempts, not attempts discarded by restarting.
Drones, dash movement, saving and online features are not included.

## Testing

Automated checks passed for all 336 mirror combinations across the three levels.
They covered unique solutions, limited reflection paths, reachable mirror
positions, resets, progression rules, result recording and the final victory.
The student also played through the campaign and confirmed that all three levels work.

To check progression, complete each relay and press Enter. The next layout and
title should appear. R should reset only the current relay. At the end, the
screen should add all three results together, and R should return to the first
rooftop with no results recorded.

## Troubleshooting

For missing-module errors when running the source, check that the terminal shows
(lastlight) and install the requirements. NumPy can be installed with
`python -m pip install numpy`. An AVX2 warning does not prevent play.
If sound is missing, check M, the volume and the Windows sound device. The game
continues silently if the audio mixer cannot start.

## Development and credits

The base Q2 release and the earlier single-puzzle Q3 version remain preserved in
their original archives. This submission keeps Q2 and Q3 separate and updates
their wording. Codex assisted with the code, generated geometry, roof texture
and synthesised sound. The font and runtime libraries are third-party materials.
The implementation should be understood and this assistance disclosed according
to institutional requirements.
