from PIL import Image, ImageDraw, ImageFont
import os
from google.adk.tools import ToolContext, exit_loop

#https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html
#canvas = Image.new("RGB", (500, 500), "white")
#image_file = os.path.join(os.path.dirname(__file__), "painting.png") #memories of painterly... DOWNLOAD IT NOW ON THE PLAYSTORE!!! HIT NEW MOBILE VR PAINTING GAME!!! MADE BY ME!!!

canvas: Image.Image
image_file = os.path.join(os.path.dirname(__file__), "painting.png")

def set_canvas(new_canvas: Image.Image) -> None:
    global canvas
    canvas = new_canvas

#def create_canvas(width: int, height: int, color: str) -> str:
#    global canvas
#    canvas = Image.new("RGB", (width, height), color)
#    return "Canvas created."

#if it is smart, it will use this for points
def draw_line(x1: int, y1: int, x2: int, y2: int, color: str) -> str:
    """Draw a line between two coordinates using the specified color."""
    ImageDraw.Draw(canvas).line((x1, y1, x2, y2), fill=color, width=3)
    canvas.save(image_file)
    return "Line drawn."

def draw_rectangle(x1: int, y1: int, x2: int, y2: int, color: str) -> str:
    """Draw a filled rectangle between two opposite corner coordinates."""
    ImageDraw.Draw(canvas).rectangle((x1, y1, x2, y2), fill=color)
    canvas.save(image_file)
    return "Rectangle drawn."


def draw_ellipse(x1: int, y1: int, x2: int, y2: int, color: str) -> str:
    """Draw a filled ellipse inside the specified bounding box."""
    ImageDraw.Draw(canvas).ellipse((x1, y1, x2, y2), fill=color)
    canvas.save(image_file)
    return "Ellipse drawn."

def draw_text(x1: int, y1: int, text: str, color: str, font_size: int) -> str:
    """Draw text at the specified coordinates using the given color and font size."""
    fnt = ImageFont.load_default(size=font_size)
    ImageDraw.Draw(canvas).text((x1, y1), text, fill=color, font=fnt)
    canvas.save(image_file)
    return "Text drawn."

#ImageDraw.arc(xy, start, end, fill=None, width=1)[source]
#this one's pretty messy
def draw_arc(x1: int, y1: int, radius: int, start_angle: int, end_angle: int, width: int, color: str) -> str:
    """Draw an arc centered at (x1, y1) with the specified radius, angles and line width."""
    ImageDraw.Draw(canvas).arc((x1 - radius, y1 - radius, x1 + radius, y1 + radius), start=start_angle, end=end_angle, fill=color, width=width)
    canvas.save(image_file)
    return "Arc drawn."

def draw_polygon(points: list[int], color: str) -> str:
    """Draw a filled polygon using a flat list of alternating x and y coordinates."""
    ImageDraw.Draw(canvas).polygon(points, fill=color)
    canvas.save(image_file)
    return "Polygon drawn."


#----------#
# Critic
#----------#

def redo_with_feedback(feedback: str) -> str:
    """Pass the critic's feedback to the painter's next iteration."""
    return f"Painter, apply this feedback on the next round: {feedback}"


def end_iterations(tool_context: ToolContext) -> str:
    """Stop the painter-critic loop."""
    exit_loop(tool_context)
    return "The drawing is complete."