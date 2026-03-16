from moviepy.editor import VideoFileClip
from PIL import Image

# Output size (max dimensions for resizing)
size = 320, 240
# Input MP4 file path
input_video = "/Users/renato/Desktop/teamboxfinal.mp4"

# Output GIF file path
output_gif = "/Users/renato/Desktop/teamboxfinal.gif"

# Open the video file
clip = VideoFileClip(input_video)


# Resize the video clip to fit within the max dimensions while maintaining aspect ratio
clip_resized = clip.resize(height=size[1]) if clip.size[1] > size[1] else clip

# Write the video as a GIF
clip_resized.write_gif(output_gif, fps=15,
                        program="ffmpeg",
                          opt="optimize",  # Lower-quality option for smaller size
                        # Limit color palette to 128 colors
                       )

print(f"GIF saved at {output_gif}")
