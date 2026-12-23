# Opus 5.6 vs Opus 5.5: chess bots

The code from the video. Claude Opus 5.6 and Claude Opus 5.5 each wrote ten chess bots in Python, and the bots played 200 games against each other.

- `mini_bot.py`: the small chess search we write in the video
- `bots/`: the twenty bots, exactly as the models wrote them. Each one has a function `choose(board, seconds)` that returns a move.

```
pip install -r requirements.txt
python mini_bot.py
```
