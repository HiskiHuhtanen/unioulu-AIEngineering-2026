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


## Design choices

I used a `LoopAgent` as the main orchestration pattern because it fits the cycle well.

The Painter and Critic are separate `LlmAgent` instances with different instructions. The Painter is told to use its tools and draw on the canvas, while the Critic is told to assess the result and either request changes or stop. The Critic can stop the loop with `end_iterations()`, and `redo_with_feedback()` sends its written improvements back to the Painter for the next round.

The Painter has six drawing tools backed by Pillow's `ImageDraw`:

- `draw_line` 
- `draw_rectangle` 
- `draw_ellipse`
- `draw_polygon`
- `draw_arc`
- `draw_text` 

The tools are pretty self-explanatory. Text makes text, and so on. The model seemed to be smart enough to figure out which one to use.

I attached the current rendered PNG to both agents with callbacks. This lets the Painter see what it has already painted and lets the Critic actually judge the visual result.

A round image is saved by the Critic before each review, starting at `round_001.png`. Saving after the Painter's turn but before the Critic responds makes the folder show the progression of the drawing over time. Really fun to look at!

## Observations

The painter paints rather bad images at start. Critic helps it a lot though, I added to its prompt to pay attention to the background as it was always forgotten by the painter. 
Still the critic might be a bit too lenient on what it passes (usually only 1-3 rounds) , prompt refinement is needed. I would like to see it get to the max 30 pictures.

At one point the model wasn't working, so I added the timeout.

It was fun working on this :)
