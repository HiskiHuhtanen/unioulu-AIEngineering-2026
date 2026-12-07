# Assignment 3: Painter and Critic

The Painter and Critic use Google ADK to iteratively create and review a drawing.

![Iteration example](iterationexample.jpg)

Given prompt: A queen ant inside its colony surrounded by other ants

## Run

From this folder, install the dependencies and start the program:

```powershell
python -m pip install -r requirements.txt
python main.py
```

Set `LEHMUS_GEMMA_ID`, `LEHMUS_BASE_URL`, and `LEHMUS_GEMMA_API_KEY` in the repository-root `.env` file. The run output is saved to `log.txt`, and the images from each round are saved in `rounds/`.
